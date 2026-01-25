import java.util.Random;
import java.util.Scanner;
import java.util.InputMismatchException;

public class Lab9 {

public static void mainMenu(Scanner s)
{
int choice;
System.out.println("1. Number Operations");
System.out.println("2. String Operations");
System.out.println("3. Quit the program");
try {
choice = s.nextInt();
if(choice == 1) 
{
subMenu1(s);
}
else if(choice == 2) 
{
subMenu2(s);
}
else if(choice == 3) {
}
else 
{
System.out.println("Choice doesn't exist. Choices are 1 , 2 or 3.");
mainMenu(s);
}
}catch(InputMismatchException e)
{
System.out.println("Choice doesn't exist");
s.nextLine();
mainMenu(s);
}
}


public static void subMenu1(Scanner s)
{
int choice;
System.out.println("1. Generate a random number between 0-10.");
System.out.println("2. Generate a random number between 65-91 as a char.");
System.out.println("3. Go back to mainMenu");
try {
choice = s.nextInt();
if(choice == 1) 
{
Random ran = new Random();
int num = ran.nextInt(11);
System.out.println("Random number = "+num);
subMenu1(s);
}
else if(choice == 2) 
{
Random ran = new Random();
int num = ran.nextInt(27)+65;
System.out.println("Random character = "+(char)num);
subMenu1(s);
}
else if(choice == 3) 
mainMenu(s);
else 
{
System.out.println("Choice doesn't exist. Choices are 1 , 2 or 3.");
subMenu1(s);
}
}catch(InputMismatchException e)
{

System.out.println("Choice doesn't exist");
s.nextLine();
subMenu1(s);
}
}


public static void subMenu2(Scanner s)
{
int choice;
String sentence;
s.nextLine(); 

System.out.println("Enter a sentence: ");
sentence = s.nextLine();

System.out.println("1. Print with all capital letters");
System.out.println("2. Print with all lower case letters");
System.out.println("3. Go back to mainMenu");
try {

choice = s.nextInt();
if(choice == 1) 
{
System.out.println(sentence.toUpperCase());
subMenu2(s);
}
else if(choice == 2) 
{
System.out.println(sentence.toLowerCase());
subMenu2(s);
}
else if(choice == 3) 
mainMenu(s);
else 
{
System.out.println("Choice doesn't exist. Choices are 1 , 2 or 3.");
subMenu2(s);
}
}catch(InputMismatchException e)
{

System.out.println("Choice doesn't exist");
//s.nextLine();
subMenu2(s);
}
}

public static void main(String[] args) {

Scanner typedInput = new Scanner(System.in);
mainMenu(typedInput); 
}
}
