#include<iostream>
#include<vector>
#include "header2.h"

int main(){
problematic();

string str="Finding Length";
int length= Length(str);
cout<<"Length= "<<length<<endl;

vector<double> v;
for(int i=0;i<=7;i++){
v.push_back(i);
}
double average;
average= avg(v);
cout<<"Average is: "<<average<<endl;
}
