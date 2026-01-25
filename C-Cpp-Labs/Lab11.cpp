/*
* The purpose of this lab is to show you how to create a class , create several
* objects of the class by utilizing constructor methods
*
*/
#include <cstdlib>
#include<string>
#include <iostream>
using namespace std;
/**Creating a class called Person*/
class person{
//Declare a private modifier
private:
/** Declare a firstName variable. */
string firstName;
/**Declare a static familyName*/
static string familyName;
// Declare a public modifier
public:
/** Create a constructor that takes a string to set
* the data field 'firstName' with a default value as 'unknown'
*/
person(){
firstName="unknown";
}
/**Create a constant getter to return the firstName*/
person(string fName,string lName){
firstName=fName;
familyName=lName;
}
/**Create a setter to change the firstName*/
void setFirst(string fName){
firstName=fName;
}
string getFirst(){
return firstName;
}
/**Create a static getter to return the lastName*/
void setFamily(string lName){
familyName=lName;
}
/**Create a static setter to change the lastName*/
string getFamily(){
return familyName;
}
};// end of class
// Initialize the familyName here to any name
string person::familyName="Johnson";
/** main method */
int main(int argc, char** argv) {
//Create an object of the class using no argument
person p1;
//Print out first name and last name of the previous object
cout<<p1.getFirst()<<" "<<p1.getFamily()<<endl;
//Create another instance by passing an argument of any name to it.

person p2("John","Lewis");
//Print out first name and last name of the previous object
cout<<p2.getFirst()<<" "<<p2.getFamily()<<endl;
//Set new value for first name of the second object using the setter method. */
p2.setFirst("James");
//Print out first name and last name of the first and second object
cout<<p1.getFirst()<<" "<<p1.getFamily()<<endl;
cout<<p2.getFirst()<<" "<<p2.getFamily()<<endl;
// end of main
return 0;
}
