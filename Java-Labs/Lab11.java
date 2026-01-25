import java.util.ArrayList;
import java.util.Arrays;
public class Lab11 {

    public static ArrayList<Double> reverse(ArrayList<Double> arr){
        ArrayList<Double> reversed=new ArrayList();
    for(int i=arr.size()-1; i>=0;i--){
            reversed.add(arr.get(i));
        }
        return reversed;
    }
    public static ArrayList<Integer> swap(ArrayList<Integer> arr, int i1, int i2){
        int temp;
        ArrayList<Integer> swapped=new ArrayList();
        temp= arr.get(i1);
        arr.set(i1, arr.get(i2));
        arr.set(i2,temp);
        return arr;
    }
    public static ArrayList<Integer> remove(ArrayList<Integer> arr, int i1){
        arr.remove(i1);
        return arr;
    }
    public static double average(ArrayList<Integer> arr){
        int sum=0;
        double avg;
        for(int i=0;i<arr.size();i++){
            sum+=arr.get(i);
        }
        avg=sum /arr.size();
        return avg;

    }
    public static ArrayList<Integer> union(ArrayList<Integer> arr1, ArrayList<Integer> arr2){
        ArrayList combined= new ArrayList(arr1);
        combined.add(arr2);
        return combined;
    }
    public static void containsString(ArrayList<String> arr, String s){

        for(int i=0; i<arr.size();i++){

        if(arr.get(i)==s){
            System.out.println("True");
        }
        }
    }
    public static ArrayList<Integer> arrtoList(int arr[]){
        ArrayList<Integer> arrL=new ArrayList();
        for(int i=0;i<arr.length;i++){

            arrL.add(arr[i]);
        }
            return arrL;

    }
    public static ArrayList<Integer> addArr(ArrayList<Integer> a1,int arr[],int index){
          for(int i=0;i<arr.length;i++){
              a1.add(index+i, arr[i]);
          }
          return a1;

    }
    public static void main(String args[]) {
    ArrayList<Double> arr=new ArrayList();
    arr.add(3.0);
    arr.add(5.0);
    arr.add(7.0);
    ArrayList<Double> reversed= reverse(arr);
    System.out.println("Reversed Array: "+ reversed);
    ArrayList<Integer> arr2=new ArrayList();
    arr2.add(3);
    arr2.add(5);
    arr2.add(7);
    swap(arr2,0,1);
    System.out.println("With Indices Swapped: "+ arr2);
    remove(arr2,1);
    System.out.println("With Index Removed: "+ arr2);
     ArrayList<Integer> arr3=new ArrayList();
     arr3.add(5);
     arr3.add(10);
     arr3.add(15);
    System.out.println("Average =  "+average(arr3));
    ArrayList unionarr=new ArrayList();
    unionarr=union(arr2,arr3);
    System.out.println("Array as a Union: "+ unionarr);
    ArrayList<String> strArr= new ArrayList();
    strArr.add("Cat");
    strArr.add("Dog");
    strArr.add("Mouse");
    strArr.add("Lion");
    containsString(strArr,"Mouse");
    int a[]= {1,3,5,7};
    System.out.println("Array as List: "+ arrtoList(a));
    System.out.println("ArrayList with Array added: "+ addArr(arr3,a,1));
    }
}
