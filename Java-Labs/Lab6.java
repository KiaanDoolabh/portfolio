import java.util.Scanner;
public class Lab6 {
public static void main(String[] args) {
Scanner scan= new Scanner(System.in);
while (scan.hasNextLine()) {
String line=scan.nextLine();
Scanner scan2=new Scanner(line);
double avg=0;
double max=0;
double min=100;
double total=0;
double arr[]= new double[5];
int x=0;
while(scan2.hasNextDouble() ) {
arr[x]=scan2.nextDouble();
x++;
}
for(int i=0;i<arr.length;i++){
if(max<arr[i])
max=arr[i];
if(min>arr[i]);
min=arr[i];
total+= arr[i];
}
avg= total/arr.length;
System.out.println("Minimum:" +min+ " "+ "Average:" +avg+ " " + "Maximum:" +max);
}
}
}
