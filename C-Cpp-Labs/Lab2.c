#include<stdio.h>

int main(){

// using printf , prompt the user to enter current overall grade
printf("Enter current grade 0-1000");
// declare a variable to hold the overall grade
double grade; 

// using scanf, scan the value and assign to the declared variable
scanf("%lf",&grade);
// using printf, prompt the user to enter final exam grade , 0 if he didn’t take the exam 
printf("Enter final grade or enter 0 if not taken"); 
// declare a variable to hold the final exam grade 
double FinalExam;
// using scanf, scan the value and assign to the final exam grade variable
scanf("%lf",&FinalExam);
// using printf , print if the this particular student passed the exam or not, make a logical expression that yields an answer in term of 0 indicating false or 1 indicating  true.  
printf("%d \n",grade+FinalExam>=600&& FinalExam>0);



return 0;

}
