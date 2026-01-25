#include<iostream>
#include<string>
#include<cstring>
#include<vector>
using namespace std;
int main()
{
cout<<"Please provide word or phrase"<<endl;
char str[200];
cin.getline(str,200);
vector<string> arr;
int i=0,j=-1,k=0;
do
{
j++;
if(str[j] == ' ' || str[j] == '\0')
{
arr.push_back(str.substring(i,k));
i=j+1;
k=-1;
}
k++;
}while(str[j]!='\0');
int length;
int s=0;
int e=0;
while(!arr.empty())
{
str = arr.front();
arr.erase(arr.begin());
length = strlen(str);
s=0,e=0;
for(i=0; i<length; i++)
{
if(str[i]=='s')
s++;
else if(str[i]=='e')
e++;
}
if(s==1 && e==1)
for(int i=0; i<length; i++)
{
if(str[i]=='s')
str[i] = str[i]-32;
else if(str[i]=='e')
str[i] = str[i]-32;
}
cout<<str<<" ";
}
}
