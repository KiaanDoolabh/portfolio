#include<stdio.h>
int main(){
//Q1. Declare and intilize all data types, choose names and values of your choice ?
char c=3;
char c1='A';
short int w=7;
int i=10;
long int l= 12;
long long int m=52;
float f=3.7f;
double d=6.1;
long double o= 60.25;

signed a;
//Q2. What is the data type of a..................
//The data type will be an integer
unsigned b;
//Q3. What is the data type of b .................
//the data type will be an integer
//Q4. What is the range of the data type.......................
//the range is 2^16
//Q5. Declare a constant double variable to represnet Oklahoma's tax.
const double tax= 4.50;
//Q6. Assign an out of range value to a char and short?
char mychar= 256;
short myshort= 66000;
//Q7. Compile the code , did the code compile , if so , what does this signal to you?
//The code did compile but gave a warning  meaning that if you go out of range of a data type it will still compile
//Q8. Assign a mismatch value 3.2f to an int and compile, if compile , what does this signal to you?
int myint=3.2f;
//The code compiles meaning that C is a weakly typed language because you can assign mismatch data types
return 0;
}

