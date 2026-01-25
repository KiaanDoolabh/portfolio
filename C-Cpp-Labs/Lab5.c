#include <cstdlib>
#include <iostream>
using namespace std;
int main(int argc, char** argv) {
// Declare two integers
int v1;
int v2;
// Prompt the user to enter two values
cout<<"Enter two values"<<endl;
// Scan the two values to the declared integers
cin>>v1,v2;
// Defining a choice label
choice:
cout<<"Select a choice:\n"
"1 for addition \n"
"2 for subtraction \n"
"3 for multiplication \n"
"any other number to quit"<<endl;
// Declare an integer for user selection
int select;
// scan the selection and go to the proper area
cin>>select;
// If choice is 1 , goto add and so on
add:
// Output the addition of the two variables
// Go to the label choice to prompt the user to select a choice
sub:
// Output the subtraction of the two variables
// Go to the label choice to prompt the user to select a choice
mult:
// Output the multiplication of the two variables
// Go to the label choice to prompt the user to select a choice
End:
return 0;
}
