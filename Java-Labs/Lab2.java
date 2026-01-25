public class Lab2 // class, has to match the file name lab1.java
{
public static void main(String[] args) // main method
{
// Makes a comment
int v1;
v1=1;
double v2;
v2=2;
boolean v3;
v3=true;
float v4;
v4=4;
byte v5;
v5=5;
char v6;
v6=6;
short v7;
v7=7;
long v8;
v8=8;
final int v9;
v9=9;
int v=2;
double m=3;
System.out.println(v+m); // It comes out as a double
System.out.println((int)v+m); // An integer casting is being used
System.out.println((int)3.3+2.3);
byte x;
x=2;
double y;
y=3.3;
System.out.println((byte)x/y);
char ch;
ch=65;
System.out.println(ch);// What is printed out is the Character A
char a = 65;
System.out.println(a); // The character A will be printed out
char b = '?';
System.out.println((int)b);// 63 is printed out
char c = 'ص';
System.out.println((int)c);// A number of 1589 is printed out
char d = 2; // provides an error , why? Because Char cannot represent a negative number
byte var1 = 127;
byte var2 = 127; // provides an error, why? 128 is out of the numeric range of a byte
short var3 = 32767;
var3 += 1; // provides an error, why? Because it exceeds the range of a byte
short var4 = 32767; // provides an error, why? It exceeds the range of a short
System.out.println(23 + "abc"); // what is the data type of the result. it is 23abc
Boolean q=true, r=false;
System.out.print( !q && !r || r);// false is printed out
System.out.print(1.3>=2);// false, because it is a false statement
String str1= "1234";
int t;
t=1234;
double l;
l=1234;
//char, var, boolean,int, string, double, float,byte, short, long
// YOUR CODE GOES HERE
System.out.println("Hello, this is my first java program ");
}
}


