// Supabase Edge Function: horae-push
// Runs on a cron schedule. Reads prayer schedules, resolved prayer content,
// and push subscriptions from horae_state. Sends web push notifications.

import { serve } from "https://deno.land/std@0.177.0/http/server.ts";
import { createClient } from "https://esm.sh/@supabase/supabase-js@2";
import webpush from "npm:web-push@3.6.7";

const VAPID_PUBLIC_KEY = Deno.env.get("VAPID_PUBLIC_KEY")!;
const VAPID_PRIVATE_KEY = Deno.env.get("VAPID_PRIVATE_KEY")!;
const VAPID_SUBJECT = Deno.env.get("VAPID_SUBJECT") || "mailto:horae@example.com";
const SUPABASE_URL = Deno.env.get("SUPABASE_URL")!;
const SUPABASE_SERVICE_ROLE_KEY = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;

webpush.setVapidDetails(VAPID_SUBJECT, VAPID_PUBLIC_KEY, VAPID_PRIVATE_KEY);

serve(async (_req) => {
  try {
    const supabase = createClient(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY);

    const { data: rows, error } = await supabase
      .from("horae_state")
      .select("user_id, data");

    if (error) throw error;
    if (!rows || rows.length === 0) {
      return respond({ message: "No users found", time: new Date().toISOString() });
    }

    const now = new Date();
    const results: any[] = [];

    for (const row of rows) {
      const state = row.data;
      if (!state) continue;

      const sub = state.pushSubscription;
      if (!sub?.endpoint || !sub?.keys?.p256dh || !sub?.keys?.auth) continue;

      const tzOffsetHours = state.timezoneOffset ?? -5;
      const utcMinutes = now.getUTCHours() * 60 + now.getUTCMinutes();
      const localMinutes = ((utcMinutes + tzOffsetHours * 60) % 1440 + 1440) % 1440;

      const hours = (state.hours || []).filter(
        (h: any) => h.enabled && (h.kind || "time") === "time" && h.time
      );

      // Pre-resolved prayer content from the client
      const resolved = state.resolvedScriptures?.entries || {};

      for (const hour of hours) {
        const [hh, mm] = hour.time.split(":").map(Number);
        const hourMinutes = hh * 60 + mm;

        // Fire if prayer time falls within [localNow - 2min, localNow]
        if (hourMinutes <= localMinutes && hourMinutes > localMinutes - 2) {
          const title = "Horae · " + (hour.title || "Prayer");

          // Use pre-resolved content if available (covers ALL prayer types)
          const res = resolved[hour.id];
          let body = "Time to pray";
          let ref = null;
          let useModal = true;

          if (res) {
            // Use summary for notification body (shorter), fall back to full text
            const snippet = res.summary || (res.text
              ? res.text.slice(0, 150) + (res.text.length > 150 ? "..." : "")
              : "");
            body = snippet || "Time to pray — tap to open Horae";
            ref = res.ref || null;
          } else {
            // No resolved content — use the hour's own body text
            body = hour.body || "Time to pray";
          }

          const payload = JSON.stringify({
            title,
            body,
            data: {
              tag: "horae-push-" + hour.id,
              hourId: hour.id,
              hourTitle: hour.title || "Prayer",
              ref,
              useModal,
              requireInteraction: false,
            },
          });

          try {
            await webpush.sendNotification(sub, payload, { TTL: 86400 });
            results.push({ user: row.user_id, hour: hour.id, status: "sent" });
          } catch (pushErr: any) {
            results.push({
              user: row.user_id,
              hour: hour.id,
              status: "failed",
              error: pushErr.message || String(pushErr),
            });

            if (pushErr.statusCode === 410 || pushErr.statusCode === 404) {
              const updatedData = { ...state, pushSubscription: null };
              await supabase
                .from("horae_state")
                .update({ data: updatedData })
                .eq("user_id", row.user_id);
              results.push({ user: row.user_id, note: "subscription expired, cleared" });
              break;
            }
          }
        }
      }
    }

    return respond({ results, time: now.toISOString() });
  } catch (err: any) {
    return respond({ error: err.message }, 500);
  }
});

function respond(data: any, status = 200) {
  return new Response(JSON.stringify(data), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}