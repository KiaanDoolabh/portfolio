(*

  Assignment: Programming Assignment 0 – Proof of Access

  Course: CS3363, Fall 2025

  Instructor: Richard Churchill

  Due: August 23, 2025 @ 11:59 PM

  Submitted: 8/22/25 9:04 PM

  Student: Kiaan Doolabh, kdoolab
*)
fun epoly([], x:real)= 0.0 | epoly(L:real list as h:: T, x:real) = h + (x * epoly(T,x));
