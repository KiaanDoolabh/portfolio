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
cin>>v1;
cin>>v2;
// Defining a choice label
choice:
cout<<"Select a choice:\n"<< "1 for addition \n"<<"2 for subtraction \n"<< "3 for multiplication \n"<<"any other number to quit"<<endl;
// Declare an integer for user selection
int select;
// scan the selection and go to the proper area
cin>>select;
// If choice is 1 , goto add and so on
if(select==1) goto add;
else if(select==2) goto sub;
else if(select==3)goto mult;
else goto End;
add:
// Output the addition of the two variables
cout<< v1+v2<<endl;
// Go to the label choice to prompt the user to select a choice
goto choice;
sub:
// Output the subtraction of the two variables
cout<< v1-v2<<endl;
// Go to the label choice to prompt the user to select a choice
goto choice;
mult:
// Output the multiplication of the two variables
cout<< v1*v2 <<endl;
// Go to the label choice to prompt the user to select a choice
goto choice;
End:
return 0;
}
