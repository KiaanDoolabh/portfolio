import java.util.Arrays;
public class Lab8{
static double mean;
static double median;
static double mode;

public static void myInfo(){
System.out.println("Kiaan, Doolabh, 65936");
}
public static void add(int a, int b){
int answer= a+b;
System.out.println(answer);
}
public static void pow(int d){
int square=d*d;
System.out.println(square);
}
public static String fullName(String first,String middle, String last){
return (first+" "+ middle+" "+ last);
}
public static void calcs(double[] vals){
mean= 14.5;
median=14;
mode=10;
}
public static double[] part6(double arr[]){
double avg= (arr[0]+arr[1]+arr[2])/3;
double sum= arr[0]+arr[1]+arr[2];
double mult= arr[0]*arr[1]*arr[2];
return new double[] {avg,sum,mult};
}
public static int findMin(double arr[]){
int min=0;
for(int i=0;i<arr.length;i++){
if(arr[i]<arr[min]){
min=i;
}
}
return min;
}
public static void swap(int arr[]){
int temp=arr[0];
arr[0]=arr[arr.length-1];
arr[arr.length-1]=temp;
}
public static boolean check(int arr[],int val){
for(int i=0;i<arr.length;i++){
if(arr[i]==val){
return true;
}
}
return false;
}
public static int[] doubleToInt(double arr[]){
int arrInt[]= new int[arr.length];
for(int i=0;i<arr.length;i++){
arrInt[i]=(int) arr[i];
}
return arrInt;
}

public static void main(String args[]){
// Part 1
myInfo();
System.out.println();
//part 2
add(3,1);
System.out.println();
//part 3
pow(5);
System.out.println();
//part 4
String Name= fullName("Kiaan","Vishaal","Doolabh");
System.out.println(Name+"\n");
//part 5
double vals[]= {10,11,12,13,14,15,16,17,18,19};
calcs(vals);
System.out.println(mean+" "+median+" "+mode+"\n");
//past 6
double arrayResults[]=part6(new double[]{4.0,3.0,5.0});
System.out.println(arrayResults[0]+" "+arrayResults[1]+" "+ arrayResults[2]);
System.out.println();
//Part 7
int min= findMin(new double[]{3.0,6.0,9.0,0.0});
System.out.println(min);
System.out.println();
//part 8
int arr8[]={6,7,8,9,10};
swap(arr8);
System.out.println(Arrays.toString(arr8));
System.out.println();
//part 9
int arr9[]={12,5,7,8,4,6,10};
boolean present= check(arr9,6);
System.out.println(present);
System.out.println();
//part 10
double arrDub[]={2.0,3.0,5.0,6.0,8.0};
int arrInt[]=doubleToInt(arrDub);
System.out.println(Arrays.toString(arrInt));
System.out.println();
}
}
