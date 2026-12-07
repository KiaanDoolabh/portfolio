/* Assignment #6 - Bonus Work, Kiaan Doolabh */

// CS3353: Data Structures and Algorithm Analysis I, Fall 2026
// Menu-driven program that sorts the most recent set of user input data
// with Insertion Sort, Selection Sort, Bubble Sort, or Shell Sort.
// Each sort works on a copy of the input, so the same input set can be
// sorted again with a different algorithm.
//
// Build:  g++ -std=c++11 -o kiaan_doolabh_6_bonus kiaan_doolabh_6_bonus.cpp
// Run:    ./kiaan_doolabh_6_bonus

#include <iostream>
#include <sstream>
#include <string>

using namespace std;

const int MAX_SIZE = 1000;

// ---------------------------------------------------------------------
// Sorting algorithms (ascending order)
// ---------------------------------------------------------------------

// Insertion Sort: grow a sorted part on the left; take the next element
// and shift larger elements right until its place is found.
void insertionSort(int a[], int n) {
    for (int i = 1; i < n; i++) {
        int key = a[i];
        int j = i - 1;
        while (j >= 0 && a[j] > key) {
            a[j + 1] = a[j];
            j--;
        }
        a[j + 1] = key;
    }
}

// Selection Sort: on every pass find the smallest remaining element and
// swap it into the next position.
void selectionSort(int a[], int n) {
    for (int i = 0; i < n - 1; i++) {
        int minIndex = i;
        for (int j = i + 1; j < n; j++) {
            if (a[j] < a[minIndex]) minIndex = j;
        }
        if (minIndex != i) {
            int temp = a[i];
            a[i] = a[minIndex];
            a[minIndex] = temp;
        }
    }
}

// Bubble Sort: compare neighbors and swap when out of order; the largest
// remaining element bubbles to the end of each pass. Stops early if a
// pass makes no swaps.
void bubbleSort(int a[], int n) {
    for (int pass = 0; pass < n - 1; pass++) {
        bool swapped = false;
        for (int j = 0; j < n - 1 - pass; j++) {
            if (a[j] > a[j + 1]) {
                int temp = a[j];
                a[j] = a[j + 1];
                a[j + 1] = temp;
                swapped = true;
            }
        }
        if (!swapped) break;
    }
}

// Shell Sort: insertion sort on elements that are 'gap' apart, starting
// with gap = n/2 and halving the gap until it is 1.
void shellSort(int a[], int n) {
    for (int gap = n / 2; gap > 0; gap /= 2) {
        for (int i = gap; i < n; i++) {
            int temp = a[i];
            int j = i;
            while (j >= gap && a[j - gap] > temp) {
                a[j] = a[j - gap];
                j -= gap;
            }
            a[j] = temp;
        }
    }
}

// ---------------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------------
void printArray(const int a[], int n) {
    for (int i = 0; i < n; i++) {
        if (i > 0) cout << " ";
        cout << a[i];
    }
    cout << endl;
}

void copyArray(const int src[], int dest[], int n) {
    for (int i = 0; i < n; i++) dest[i] = src[i];
}

// Reads integers from 'text' into data[]. Returns the count, or -1 if a
// value is not an integer.
int parseData(const string& text, int data[]) {
    istringstream in(text);
    string token;
    int count = 0;
    while (in >> token && count < MAX_SIZE) {
        istringstream num(token);
        int value;
        char extra;
        if (!(num >> value) || (num >> extra)) return -1;
        data[count++] = value;
    }
    return count;
}

void printMenu() {
    cout << endl;
    cout << "M E N U" << endl;
    cout << "Input Data (0), Insertion Sort (1), Selection Sort (2)," << endl;
    cout << "Bubble Sort (3), Shell Sort (4), Exit Program (5)" << endl;
    cout << "Choose? ";
}

int main() {
    int input[MAX_SIZE];     // most recent input set
    int work[MAX_SIZE];      // copy that gets sorted
    int size = 0;
    bool hasData = false;

    string line;
    while (true) {
        printMenu();
        if (!getline(cin, line)) break;   // end of input

        istringstream in(line);
        string choice;
        if (!(in >> choice)) continue;     // empty line: show menu again

        string rest;
        getline(in, rest);                 // anything typed after the choice

        if (choice == "0") {
            // Data may be typed on the same line ("0 9 7 6") or on the next.
            if (rest.find_first_not_of(" \t\r") == string::npos) {
                cout << "Enter data (integers separated by spaces): ";
                if (!getline(cin, rest)) break;
            }
            int temp[MAX_SIZE];
            int count = parseData(rest, temp);
            if (count <= 0) {
                cout << "Invalid data. Please enter integers separated by spaces." << endl;
                continue;
            }
            copyArray(temp, input, count);
            size = count;
            hasData = true;
            printArray(input, size);
        } else if (choice == "1" || choice == "2" || choice == "3" || choice == "4") {
            if (!hasData) {
                cout << "No data yet. Please choose Input Data (0) first." << endl;
                continue;
            }
            copyArray(input, work, size);
            if (choice == "1")      insertionSort(work, size);
            else if (choice == "2") selectionSort(work, size);
            else if (choice == "3") bubbleSort(work, size);
            else                    shellSort(work, size);
            printArray(work, size);
        } else if (choice == "5") {
            cout << "Exiting program." << endl;
            break;
        } else {
            cout << "Invalid choice. Please choose 0, 1, 2, 3, 4, or 5." << endl;
        }
    }
    return 0;
}
