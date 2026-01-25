#|
  Assignment: Programming Assignment 3 – Scheme myf4 with Tail Recursion
  Course: CS3363, Fall 2025
  Instructor: Richard Churchill
  Due: October 4, 2025 @ 11:59 PM
  Student: Kiaan Doolabh, kdoolab

  Description:
  Implements myf4 (tail-recursive, linear-time) and myf4-slow (naive recursive)
  Also provides a test function that compares outputs for n = 1..10 and prints
  an indication that the check passed for each n.

  Instructions for MIT Scheme:
  1. Save this file as p3.scm
  2. Run MIT Scheme (on csx or locally)
  3. Load file with: (load "p3.scm")
  4. Test with: (test-myf4)
|#

(define (myf4 n)
  (if (<= n 0)
      0
      (letrec
          ((loop
             (lambda (a b c d k)
               ;; a = myf4(k-4)
               ;; b = myf4(k-3)
               ;; c = myf4(k-2)
               ;; d = myf4(k-1)
               ;; Tail-recursive step shifts window forward each call
               (if (= k 1)
                   d
                   (loop b c d (+ a b c d) (- k 1))))))
        (loop 0 0 0 1 n))))

(define (myf4-slow n)
  ;; Non-tail-recursive version of myf4 for comparison.
  (cond
    ((<= n 0) 0)
    ((= n 1) 1)
    (else
     (+ (myf4-slow (- n 4))
        (myf4-slow (- n 3))
        (myf4-slow (- n 2))
        (myf4-slow (- n 1))))))

(define (test-myf4)
  ;; Compares results of myf4 and myf4-slow for n = 1..10.
  (display "Testing myf4 vs myf4-slow for n = 1..10") (newline)
  (let loop ((i 1) (all-ok? #t))
    (if (> i 10)
        (begin
          (if all-ok?
              (begin (display "All checks passed for n = 1..10.") (newline))
              (begin (display "One or more checks FAILED for n = 1..10.") (newline)))
          'done)
        (let ((fast (myf4 i))
              (slow (myf4-slow i)))
          (display "n=") (display i)
          (display ": myf4=") (display fast)
          (display " myf4-slow=") (display slow)
          (if (= fast slow)
              (begin (display " -> OK") (newline)
                     (loop (+ i 1) all-ok?))
              (begin (display " -> MISMATCH") (newline)
                     (loop (+ i 1) #f)))))))
