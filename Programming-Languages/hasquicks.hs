{-
  Assignment: Programming Assignment 2 – Haskell Quicksort Function

  Course: CS3363, Fall 2025

  Instructor: Richard Churchill

  Due: September 20, 2025 @ 11:59 PM

  Student: Kiaan Doolabh, Kdoolab



  Description:

This file defines a Haskell function `hasquicks` that sorts a list of real
    numbers using the Quicksort algorithm. The implementation demonstrates the
    use of list comprehensions in Haskell. Duplicate values are retained in the
    output (i.e., no duplicate removal is performed).

  How to Run in GHCi:
        1. Load this file into ghci:
               ghci hasquicks.hs
        2. Call the function with a list of real values:
               hasquicks [3, 1, 4, 1, 5, 9, 2]
           Expected output:
               [1,1,2,3,4,5,9]
Citations:
    - Haskell Quicksort reference: "Quicksort in Haskell" on Rosetta Code
      (https://rosettacode.org/wiki/Sorting_algorithms/Quicksort#Haskell)
      Adapted with changes to meet course requirements, including variable
      renaming, documentation, and clarity improvements.
-}
-- | hasquicks: Sorts a list of real numbers using Quicksort and list comprehensions.
--   The function:
--     1. Selects a pivot (the first element of the list).
--     2. Partitions the list into elements <= pivot and > pivot.
--     3. Recursively sorts both partitions.
--     4. Concatenates the sorted left list, pivot, and sorted right list.
--
--   Duplicates are preserved in the result.
--
--   Example:
--     hasquicks [3, 1, 4, 1, 5, 9, 2]
--     => [1,1,2,3,4,5,9]
hasquicks :: (Ord a) => [a] -> [a]
hasquicks []     = []  -- Base case: empty list is already sorted
hasquicks (p:xs) =
    -- Recursive case: pick pivot 'p', partition remaining elements,
    -- sort partitions, then concatenate
    hasquicks [x | x <- xs, x <= p]   -- Elements <= pivot
    ++ [p]                            -- Pivot in the middle
    ++ hasquicks [x | x <- xs, x > p] -- Elements > pivot
