#ifndef Function_H
#define Function_H
#include<iostream>
#include<string>
#include<vector>
#include "header1.h"
using namespace std;

int Length(const string &str){
return str.size();
}
double avg(const vector<double> &v){
double elements=0.0;
int i;
double avg;
for(i=0;i<v.size();i++){
elements=elements + v[i];
}
avg= elements/v.size();
return avg;
}
void problematic(){
cout<<"test"<<endl;
}
#endif
