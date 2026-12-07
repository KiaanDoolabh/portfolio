/* Assignment #5, Kiaan Doolabh */

#include <iostream>
#include <fstream>
#include <string>
#include <queue>
#include <cstdlib>
using namespace std;

struct Node {
    int key;
    Node* left;
    Node* right;
    Node(int k) : key(k), left(NULL), right(NULL) {}
};

Node* root = NULL;

void destroy(Node* node) {
    if (node == NULL) return;
    destroy(node->left);
    destroy(node->right);
    delete node;
}

Node* insert(Node* node, int key) {
    if (node == NULL) return new Node(key);
    if (key < node->key) node->left = insert(node->left, key);
    else if (key > node->key) node->right = insert(node->right, key);
    return node;
}

void create(int size) {
    destroy(root);
    root = NULL;
    ifstream file("Apache_Logs.txt");
    string line;
    int count = 0;
    while (count < size && getline(file, line)) {
        size_t dot = line.find('.');
        if (dot == string::npos) continue;
        root = insert(root, atoi(line.substr(0, dot).c_str()));
        count++;
    }
}

bool search(int key) {
    Node* node = root;
    while (node != NULL) {
        if (key == node->key) return true;
        node = (key < node->key) ? node->left : node->right;
    }
    return false;
}

void breadthFirst() {
    if (root == NULL) return;
    queue<Node*> q;
    q.push(root);
    while (!q.empty()) {
        Node* node = q.front();
        q.pop();
        cout << node->key << " ";
        if (node->left != NULL) q.push(node->left);
        if (node->right != NULL) q.push(node->right);
    }
}

void preorder(Node* node) {
    if (node == NULL) return;
    cout << node->key << " ";
    preorder(node->left);
    preorder(node->right);
}

void inorder(Node* node) {
    if (node == NULL) return;
    inorder(node->left);
    cout << node->key << " ";
    inorder(node->right);
}

void postorder(Node* node) {
    if (node == NULL) return;
    postorder(node->left);
    postorder(node->right);
    cout << node->key << " ";
}

Node* remove(Node* node, int key) {
    if (node == NULL) {
        cout << "There is no such node in the tree!\n";
        return NULL;
    }
    if (key < node->key) node->left = remove(node->left, key);
    else if (key > node->key) node->right = remove(node->right, key);
    else if (node->left == NULL || node->right == NULL) {
        // no children or one child
        Node* child = (node->left != NULL) ? node->left : node->right;
        delete node;
        return child;
    } else {
        // two children: replace with inorder successor
        Node* successor = node->right;
        while (successor->left != NULL) successor = successor->left;
        node->key = successor->key;
        node->right = remove(node->right, successor->key);
    }
    return node;
}

int main() {
    int choice, value;
    while (true) {
        cout << "\n                         M E N U\n";
        cout << "Create (0), Search (1), Breadth-First Traversal (2)\n";
        cout << "Depth-First Traversal: preorder (3), inorder (4), postorder (5)\n";
        cout << "Delete (6), Exit Program (7)\n\n";
        cout << "                         Choose? ";
        if (!(cin >> choice) || choice == 7) break;

        switch (choice) {
            case 0:
                cin >> value;
                while (value < 10 || value > 30) {
                    cout << "Enter a size between 10 and 30: ";
                    cin >> value;
                }
                create(value);
                break;
            case 1:
                cin >> value;
                if (search(value)) cout << "Node " << value << " is found in the tree!\n";
                else cout << "There is no such node in the tree!\n";
                break;
            case 2: breadthFirst(); cout << "\n"; break;
            case 3: preorder(root); cout << "\n"; break;
            case 4: inorder(root); cout << "\n"; break;
            case 5: postorder(root); cout << "\n"; break;
            case 6:
                cin >> value;
                root = remove(root, value);
                break;
        }
    }
    destroy(root);
    return 0;
}
