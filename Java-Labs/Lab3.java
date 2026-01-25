import java.util.Scanner;
public class Lab3 {
public static void main(String[] args) {
Scanner s=new Scanner(System.in);

String firstName="Kiaan";
int age= 18;
char middleName= 'v';
double grade=87.72;
String height="5'6\"";
System.out.println(firstName +"  "+ age);
System.out.println(" "+firstName +","+ age);
System.out.println(firstName+"	"+"Age="+age+","+"Score="+grade);
System.out.printf("%S %c,%d\t'%5.1f'\n",firstName,middleName,age,grade);
System.out.printf("%s %C,%-3d\t'%-10.3f'\n",firstName,middleName,age,grade);
System.out.println("My length is"+height);
}
}

