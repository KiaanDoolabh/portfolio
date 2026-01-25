/*
 * Lab12, the purpose of this lab is to improve your skills in handling c strings 
 * with pointers . 
 * use of : strlen ,string concatenation strcat, compare strcmp,
 * copy strcpy and search strrchr  
 *
 */
#include <cstdlib>
#include <iostream>
#include<cstring>


using namespace std;
/**
 * Create a method that prompts the user for only lowercase letters to represent
 * a name.
 * Start a Label, then prompt the user to enter a name
 * Make a static char array to represent the name with size 30 
 * use scanf to scan for the name , specifier for char is %s
 * Declare a flag with a premise that the name is not all lowercase
 * Loop the length of the name , use strlen(name) for the length of name 
 * The loop checks if the name is all lowercase letters
 * If the user provides invalid characters other than lowercase,goto label  
 * @return pointer of Char 
 */
char * setName(){
 lowercase:

 printf("Enter Name: ");

static char Name[30];
scanf("%s",Name);
bool isLower=false;
for(int i=0;i<strlen(Name);i++){
   if(!(Name[i]>='a'&&Name[i]<='z')){
      printf("Not Valid\n");
      goto lowercase;
   }
}
return Name;
}
/**
 * Similar to the previous method ,
 * It restricts providing characters other than digits
 * @return 
 */
char * setBadge(){
 badge:
 printf("Enter Badge Name: ");
 static char badge[30];
 scanf("%s",badge);
 bool isNum=false;
    for(int i=0;i<strlen(badge);i++){
      if(!(badge[i]>='0'&&badge[i]<='9')){
         printf("Not Valid\n");
         goto badge;
      }
    }
    return badge;
}
/**
 * Similar to the previous method ,
 * It restricts providing characters other than uppercase
 * @return 
 */
char * setComp(){
  uppercase:
  printf("Enter Comp Name: ");
  static char comp[30];
  scanf("%s",comp);
  bool isUpper=false;
  for(int i=0;i<strlen(comp);i++){
   if(!(comp[i]>='A'&&comp[i]<='Z')){
      printf("Not Valid\n");
      goto uppercase;
   }
  }
  return comp;
}

int main(int argc, char** argv) {
   // Declare a name pointer and set it using setName
   char *name=setName();
  
   // Declare a badge pointer and set it using the method
   char *badge=setBadge();
   // Declare a company pointer and set it using the method
   char *comp=setComp();
   // Declare a character array of size 30
   char email[30];
   // COPY name TO email
   strcpy(email,name);
   //Concatenate email with '.' 
   strcat(email,".");
   //Concatenate badge with email
   strcat(email,badge);
   //Concatenate @ with email
   strcat(email,"@");
   //Concatenate company name with email
   strcat(email,comp);
   // Add a domain by concatenating .edu with email
   strcat(email,".edu");
   // Search for the last occurrence of . 
   char *lastPeriod=strrchr(email,'.');    
   // Change the values next of the pointer to make '.edu' all uppercase 
   for(int i=1;i<strlen(lastPeriod);i++){

   // Subtract -32 from the letters and that will make it uppercase
   lastPeriod[i] -=32;
   }
   // answer will be .EDU
   
   
   
   // Use strcmp to compare the previous pointer to ".EDU"
   if(strcmp(lastPeriod,".EDU")==0)
   printf("equal\n");
else
printf("Not Equal\n");
   // Print the email using printf, the specifier  is %s
   printf("\n%s\n",email);
   
   //an outcome will look like :  sadiq.1234@OKSTATE.EDU
 
   return 0;
}

