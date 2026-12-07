/* Assignment #3, Kiaan Doolabh */

#include <iostream>
#include <fstream>
#include <sstream>
#include <string>
#include <stdexcept>
#include <limits>

using namespace std;

template <class T>
class Stack {
public:
    Stack() : head(nullptr) {}
    ~Stack() { clear(); }

    // Remove
    void clear() {
        while (!isEmpty())
            pop();
    }

    bool isEmpty() const {
        return head == nullptr;
    }

    // Return the top element
    T& topEl() {
        if (isEmpty())
            throw underflow_error("topEl() called on an empty stack");
        return head->info;
    }

    // Remove the top element
    T pop() {
        if (isEmpty())
            throw underflow_error("pop() called on an empty stack");
        Node* tmp = head;
        T el = tmp->info;
        head = head->next;
        delete tmp;
        return el;
    }

    // Place a new element on top
    void push(const T& el) {
        head = new Node(el, head);
    }

private:
    struct Node {
        T info;
        Node* next;
        Node(const T& el, Node* ptr = nullptr) : info(el), next(ptr) {}
    };
    Node* head;
    
    Stack(const Stack&);
    Stack& operator=(const Stack&);
};


string convert(int number, int base, int width) {
    const char digits[] = "0123456789abcdef";
    Stack<char> stack;
    int count = 0;

    do {
        stack.push(digits[number % base]);   
        number /= base;                      
        count++;
    } while (number > 0);

    while (count < width) {                 
        stack.push('0');
        count++;
    }

    string result;
    while (!stack.isEmpty())
        result += stack.pop();              
    return result;
}

// Split a dotted-decimal IP
bool parseIP(const string& ip, int octets[4]) {
    stringstream ss(ip);
    string part;
    int i = 0;
    while (getline(ss, part, '.')) {
        if (i >= 4 || part.empty())
            return false;
        for (size_t k = 0; k < part.size(); k++)
            if (!isdigit(static_cast<unsigned char>(part[k])))
                return false;
        int value = stoi(part);
        if (value < 0 || value > 255)
            return false;
        octets[i++] = value;
    }
    return i == 4;
}

// Read the next non-empty record and return its first field
bool nextIP(ifstream& log, string& ip) {
    string line;
    while (getline(log, line)) {
        stringstream ss(line);
        if (ss >> ip)
            return true;
    }
    return false;
}

void printMenu() {
    cout << "M E N U" << endl;
    cout << "Binary (0), Octal (1), Hexadecimal (2)" << endl;
    cout << "Exit Program (3)" << endl;
    cout << "Choose? ";
}

int main() {
    ifstream log("Apache_Logs.txt");
    if (!log) {
        cout << "Error: could not open Apache_Logs.txt" << endl;
        return 1;
    }

    const int    bases[]  = { 2, 8, 16 };
    const int    widths[] = { 8, 4, 2 };
    const string names[]  = { "binary", "octal", "hexadecimal" };

    int choice;
    while (true) {
        printMenu();

        if (!(cin >> choice)) {
            if (cin.eof())
                break;
            cin.clear();
            cin.ignore(numeric_limits<streamsize>::max(), '\n');
            cout << "Invalid choice. Please enter 0, 1, 2, or 3." << endl << endl;
            continue;
        }

        if (choice == 3)
            break;

        if (choice < 0 || choice > 2) {
            cout << "Invalid choice. Please enter 0, 1, 2, or 3." << endl << endl;
            continue;
        }

        string ip;
        if (!nextIP(log, ip)) {
            cout << "No more IP addresses in the log file." << endl << endl;
            continue;
        }

        int octets[4];
        if (!parseIP(ip, octets)) {
            cout << ip << " is not a valid IPv4 address." << endl << endl;
            continue;
        }

        cout << ip << " -> ";
        for (int i = 0; i < 4; i++) {
            cout << convert(octets[i], bases[choice], widths[choice]);
            if (i < 3)
                cout << ".";
        }
        cout << " (" << names[choice] << ")" << endl << endl;
    }

    log.close();
    return 0;
}
