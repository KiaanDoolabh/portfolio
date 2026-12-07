# CS 3353: Data Structures and Algorithm Analysis I (Fall 2026)

C++ assignments. Each one is a single file with a console menu, and the data structures are written by hand rather than taken from the STL.

| File | Topic | Summary |
|---|---|---|
| `hw2_linked_lists.cpp` | Singly and doubly linked lists | Loads IP addresses from an Apache access log, then supports insert and delete at either end, search-and-delete, and printing. |
| `hw3_stack_base_conversion.cpp` | Stack | A hand-written stack that converts each octet of logged IP addresses to binary, octal or hexadecimal. |
| `hw4_recursive_routes.cpp` | Recursion and backtracking | Lists every path through an R×C grid that moves down, right or diagonally. |
| `hw5_binary_search_tree.cpp` | Binary search tree | Build, search, delete, breadth-first traversal, and pre/in/post-order traversals. |
| `hw6_sorting.cpp` | Sorting | Insertion, selection, bubble and Shell sort on user input. |

```bash
g++ -std=c++17 -o hw5 hw5_binary_search_tree.cpp && ./hw5
```

HW2, HW3 and HW5 read `Apache_Logs.txt`. That log was provided by the course and isn't included here. Any Apache-format access log works.
