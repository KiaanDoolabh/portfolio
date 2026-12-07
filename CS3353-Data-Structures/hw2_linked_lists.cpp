/* Assignment #2, Kiaan Doolabh */
 
#include <iostream>
#include <fstream>
#include <string>
using namespace std;
 
// Nodes
struct SNode {
    string ip;
    SNode* next;
};
 
struct DNode {
    string ip;
    DNode* prev;
    DNode* next;
};
 
// Reads the next line and returns IP 
bool readIP(ifstream& file, string& ip) {
    string line;
    if (!getline(file, line)) return false;
    ip = line.substr(0, line.find(' '));
    return true;
}
 
// SLL
void sllInsertHead(SNode*& head, string ip) {
    head = new SNode{ip, head};
}
 
void sllInsertTail(SNode*& head, string ip) {
    SNode* node = new SNode{ip, nullptr};
    if (head == nullptr) {
        head = node;
        return;
    }
    SNode* cur = head;
    while (cur->next != nullptr) cur = cur->next;
    cur->next = node;
}
 
void sllDeleteHead(SNode*& head) {
    if (head == nullptr) {
        cout << "Error: the list is empty!" << endl;
        return;
    }
    SNode* temp = head;
    head = head->next;
    delete temp;
}
 
void sllDeleteTail(SNode*& head) {
    if (head == nullptr) {
        cout << "Error: the list is empty!" << endl;
        return;
    }
    if (head->next == nullptr) {          
        delete head;
        head = nullptr;
        return;
    }
    SNode* cur = head;
    while (cur->next->next != nullptr) cur = cur->next;   
    delete cur->next;
    cur->next = nullptr;
}
 
void sllSearchDelete(SNode*& head, string ip) {
    if (head == nullptr) {
        cout << "Error: the list is empty!" << endl;
        return;
    }
    if (head->ip == ip) {
        sllDeleteHead(head);
        return;
    }
    SNode* prev = head;
    while (prev->next != nullptr && prev->next->ip != ip) prev = prev->next;
    if (prev->next == nullptr) {
        cout << "There is no such node in the list!" << endl;
        return;
    }
    SNode* target = prev->next;
    prev->next = target->next;
    delete target;
}
 
void sllPrint(SNode* head) {
    if (head == nullptr) {
        cout << "The list is empty!" << endl;
        return;
    }
    for (SNode* cur = head; cur != nullptr; cur = cur->next) cout << cur->ip << " ";
    cout << endl;
}
 
// DLL
void dllInsertHead(DNode*& head, DNode*& tail, string ip) {
    DNode* node = new DNode{ip, nullptr, head};
    if (head == nullptr) tail = node;
    else head->prev = node;
    head = node;
}
 
void dllInsertTail(DNode*& head, DNode*& tail, string ip) {
    DNode* node = new DNode{ip, tail, nullptr};
    if (tail == nullptr) head = node;
    else tail->next = node;
    tail = node;
}
 
// Frees Node From List
void dllRemove(DNode*& head, DNode*& tail, DNode* node) {
    if (node->prev != nullptr) node->prev->next = node->next;
    else head = node->next;
    if (node->next != nullptr) node->next->prev = node->prev;
    else tail = node->prev;
    delete node;
}
 
void dllDeleteHead(DNode*& head, DNode*& tail) {
    if (head == nullptr) {
        cout << "Error: the list is empty!" << endl;
        return;
    }
    dllRemove(head, tail, head);
}
 
void dllDeleteTail(DNode*& head, DNode*& tail) {
    if (tail == nullptr) {
        cout << "Error: the list is empty!" << endl;
        return;
    }
    dllRemove(head, tail, tail);
}
 
void dllSearchDelete(DNode*& head, DNode*& tail, string ip) {
    if (head == nullptr) {
        cout << "Error: the list is empty!" << endl;
        return;
    }
    DNode* cur = head;
    while (cur != nullptr && cur->ip != ip) cur = cur->next;
    if (cur == nullptr) {
        cout << "There is no such node in the list!" << endl;
        return;
    }
    dllRemove(head, tail, cur);
}
 
void dllPrint(DNode* head) {
    if (head == nullptr) {
        cout << "The list is empty!" << endl;
        return;
    }
    for (DNode* cur = head; cur != nullptr; cur = cur->next) cout << cur->ip << " ";
    cout << endl;
}
 
// Main
int main() {
    // Reads the log file
    ifstream sllFile("Apache_Logs.txt");
    ifstream dllFile("Apache_Logs.txt");
    if (!sllFile || !dllFile) {
        cout << "Error: could not open Apache_Logs.txt" << endl;
        return 1;
    }
 
    SNode* sHead = nullptr;
    DNode* dHead = nullptr;
    DNode* dTail = nullptr;
 
    int choice;
    string ip;
 
    while (true) {
        cout << "\nM E N U" << endl;
        cout << "SLL: IH(0), IT(1), DH(2), DT(3), SD(4), PS(5)" << endl;
        cout << "DLL: IH(6), IT(7), DH(8), DT(9), SD(10), PD(11)" << endl;
        cout << "Exit Program (12)" << endl;
        cout << "Choose? ";
        if (!(cin >> choice)) break;
 
        switch (choice) {
        case 0:
            if (readIP(sllFile, ip)) sllInsertHead(sHead, ip);
            else cout << "Error: no more IP addresses in the log file!" << endl;
            break;
        case 1:
            if (readIP(sllFile, ip)) sllInsertTail(sHead, ip);
            else cout << "Error: no more IP addresses in the log file!" << endl;
            break;
        case 2:  sllDeleteHead(sHead); break;
        case 3:  sllDeleteTail(sHead); break;
        case 4:  cin >> ip; sllSearchDelete(sHead, ip); break;
        case 5:  sllPrint(sHead); break;
        case 6:
            if (readIP(dllFile, ip)) dllInsertHead(dHead, dTail, ip);
            else cout << "Error: no more IP addresses in the log file!" << endl;
            break;
        case 7:
            if (readIP(dllFile, ip)) dllInsertTail(dHead, dTail, ip);
            else cout << "Error: no more IP addresses in the log file!" << endl;
            break;
        case 8:  dllDeleteHead(dHead, dTail); break;
        case 9:  dllDeleteTail(dHead, dTail); break;
        case 10: cin >> ip; dllSearchDelete(dHead, dTail, ip); break;
        case 11: dllPrint(dHead); break;
        case 12: return 0;
        default: cout << "Invalid choice!" << endl;
        }
    }
    return 0;
}
 
