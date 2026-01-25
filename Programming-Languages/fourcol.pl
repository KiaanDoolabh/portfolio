/* 
   fourcol.pl
   Assignment: Programming Assignment 7 – Four-Color Map Problem (South America)
   Course: CS3363, Fall 2025
   Instructor: Richard Churchill
   Student: Kiaan Doolabh, kdoolab
   Due: December 4, 2025 11:59PM

   Description:
   This Prolog program solves the four-color map problem for the 
   mainland countries of South America using ISO 3166-1 alpha-3 codes.
   Colors: r = red, g = green, b = blue, p = purple.

   The program ensures that no two bordering countries share the same color.
   To run the solution:

       ?- solve(Map).

   Output example:
       Map = [ARG-r, BOL-g, BRA-b, CHL-p, COL-r, ...].
*/

/* -----------------------
   COUNTRY ADJACENCY FACTS
------------------------*/

% Format: adj(Country1, Country2). Adjacency is bidirectional.
adj(ARG, BOL). adj(ARG, CHL). adj(ARG, PRY). adj(ARG, URY). adj(ARG, BRA).
adj(BOL, PER). adj(BOL, CHL). adj(BOL, PRY). adj(BOL, BRA). 
adj(BRA, VEN). adj(BRA, COL). adj(BRA, GUY). adj(BRA, SUR). adj(BRA, GUF).
adj(CHL, PER).
adj(COL, ECU). adj(COL, VEN). adj(COL, BRA). 
adj(ECU, PER).
adj(GUF, BRA). adj(GUF, SUR).
adj(GUY, BRA). adj(GUY, VEN). adj(GUY, SUR).
adj(PRY, BRA). adj(PRY, BOL). adj(PRY, ARG).
adj(PER, CHL). adj(PER, BOL). adj(PER, BRA). adj(PER, ECU).
adj(SUR, BRA). adj(SUR, GUF). adj(SUR, GUY).
adj(URY, ARG). adj(URY, BRA).
adj(VEN, COL). adj(VEN, BRA). adj(VEN, GUY).

/* -----------------------
   AVAILABLE COLORS
------------------------*/
color(r).  % red
color(g).  % green
color(b).  % blue
color(p).  % purple

/* -----------------------
   HELPER PREDICATE
------------------------*/

% Ensure two colors are different
different(C1, C2) :- C1 \= C2.

% Check adjacency constraints: two neighboring countries cannot share the same color
check_adjacency(_, []).
check_adjacency(Map, [Country-Color | Rest]) :-
    % For each neighbor, enforce different color
    forall(adj(Country, Neighbor), (
        member(Neighbor-NColor, Map) -> different(Color, NColor); true
    )),
    check_adjacency(Map, Rest).

/* -----------------------
   MAIN SOLVE PREDICATE
------------------------*/

solve(Map) :-
    % List all countries and associate each with a variable for its color
    Map = [
        ARG-ARGC, BOL-BOLC, BRA-BRAC, CHL-CHLC, COL-COLC,
        ECU-ECUC, GUF-GUFC, GUY-GUYC, PRY-PRYC, PER-PERC,
        SUR-SURC, URY-URYC, VEN-VENC
    ],

    % Assign a color to each country
    color(ARGC), color(BOLC), color(BRAC), color(CHLC),
    color(COLC), color(ECUC), color(GUFC), color(GUYC),
    color(PRYC), color(PERC), color(SURC), color(URYC), color(VENC),

    % Enforce adjacency constraints
    check_adjacency(Map, Map).
