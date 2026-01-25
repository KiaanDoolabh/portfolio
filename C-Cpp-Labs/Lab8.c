#include<iostream>
#include<string>
#include<list>
using namespace std;
int main()
{
string str;
getline(cin,str);
list<string> arr;
int i=0,j=-1,k=0;
do
{
j++;
if(str[j] == ' ' || str[j] == '\0')
{
arr.push_back(str.substr(i,k)); //CREATE A LIST OF THE WORDS IN THE GIVEN SENTENCE
i=j+1;
k=-1;
}
k++;
}while(str[j]!='\0');


int length,s=0,e=0;
while(!arr.empty()) //USE THE OBTAINED LIST TO INDIVIDUALLY ACCESS THE WORDS.
{
str = arr.front();
arr.pop_front();
length = str.length();
s=0,e=0;
for(i=0; i<length; i++)
{
if(str[i]=='s') //FIND NUMBER OF e AND s IN THE GIVEN SENTENCE
s++;
else if(str[i]=='e')
e++;
}
if(s==1 && e==1) //IF NUMBER OF e & s IN THE WORD IS 1
for(int i=0; i<length; i++)
{
if(str[i]=='s')
str[i] = str[i]-32; //DIFFERENCE BETWEEN LOWER CASE AND UPPER CASE IS 32
else if(str[i]=='e')
str[i] = str[i]-32;
}
cout<<str<<" ";
}
}
