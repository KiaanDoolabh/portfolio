#include <iostream>
#include <vector>
using namespace std;
int main() {
int n,m;
cout<<"Enter number of elements in the first array: ";
cin>>n;
int a[100000];
cout<<"Enter elements of first array: ";
for(int i=0;i<n;i++)
cin>>a[i];
cout<<"Enter number of elements in the second array: ";
cin>>m;
cout<<"Enter elements of second array: ";
vector<int>v(m);
for(int i=0;i<m;i++)
cin>>v[i];
int ind;
cout<<"Enter the specific index: ";
cin>>ind;
vector<int>temp;
for(int i=0;i<ind;i++)
temp.push_back(a[i]);
for(int i=0;i<v.size();i++)
temp.push_back(v[i]);
for(int i=ind;i<n;i++)
temp.push_back(a[i]);
for(int i=0;i<n+m;i++)
a[i] = temp[i];
cout<<"Output using array: ";
for(int i=0;i<n+m;i++)
cout<<a[i]<<" ";
cout<<"\n";
cout<<"Output using vector: ";
for(int i=0;i<temp.size();i++)
cout<<temp[i]<<" ";
cout<<"\n";
return 0;
}
