/* Homework #4, Kiaan Doolabh */

// CS 3353: Data Structures and Algorithm Analysis I, Fall 2026


#include <iostream>
#include <vector>
#include <limits>

using namespace std;

// Prints one route in the format [ 1, 4, 7, 8, 9 ]
void printRoute(const vector<int>& route)
{
    cout << "[ ";
    for (size_t i = 0; i < route.size(); i++)
    {
        cout << route[i];
        if (i + 1 < route.size())
            cout << ", ";
    }
    cout << " ]" << endl;
}

// Recursively discovers every route
void discoverRoutes(int row, int col, int rows, int cols, vector<int>& route)
{
    route.push_back(row * cols + col + 1);

    // Base case
    if (row == rows - 1 && col == cols - 1)
    {
        printRoute(route);
    }
    else
    {
        // Inductive clause
        if (row + 1 < rows)                      // move down
            discoverRoutes(row + 1, col, rows, cols, route);
        if (col + 1 < cols)                      // move right
            discoverRoutes(row, col + 1, rows, cols, route);
        if (row + 1 < rows && col + 1 < cols)    // move diagonally down-right
            discoverRoutes(row + 1, col + 1, rows, cols, route);
    }

    // Backtrack
    route.pop_back();
}

// Reads one integer;
bool readInt(int& value)
{
    if (cin >> value)
        return true;
    if (cin.eof())
        return false;
    cin.clear();
    cin.ignore(numeric_limits<streamsize>::max(), '\n');
    return false;
}

void printMenu()
{
    cout << endl;
    cout << "                    M E N U" << endl;
    cout << endl;
    cout << "    Number of Rows (0), Number of Columns (1)," << endl;
    cout << "    Start Discovery (2), Exit Program (3)" << endl;
    cout << endl;
    cout << "                    Choose? ";
}

int main()
{
    int rows = 0;   
    int cols = 0; 
    int choice;

    while (true)
    {
        printMenu();

        if (!readInt(choice))
        {
            if (cin.eof())
                break;
            cout << "Invalid choice. Please enter 0, 1, 2, or 3." << endl;
            continue;
        }

        if (choice == 0)                    // Number of Rows
        {
            int value;
            if (readInt(value) && value > 0)
                rows = value;
            else if (!cin.eof())
                cout << "Number of Rows must be a positive integer." << endl;
        }
        else if (choice == 1)               // Number of Columns
        {
            int value;
            if (readInt(value) && value > 0)
                cols = value;
            else if (!cin.eof())
                cout << "Number of Columns must be a positive integer." << endl;
        }
        else if (choice == 2)               // Start Discovery
        {
            if (rows <= 0 || cols <= 0)
            {
                cout << "Please enter the Number of Rows (0) and "
                     << "Number of Columns (1) first." << endl;
            }
            else
            {
                vector<int> route;
                discoverRoutes(0, 0, rows, cols, route);
            }
        }
        else if (choice == 3)               // Exit Program
        {
            break;
        }
        else
        {
            cout << "Invalid choice. Please enter 0, 1, 2, or 3." << endl;
        }
    }

    return 0;
}
