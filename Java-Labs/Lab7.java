class Lab7 {
    public static void main(String[] args) {


double a[][]={{2,3}, {4,5}};

double d= a[0][0]*a[1][1]-a[0][1]*a[1][0];
double b[][]=new double[2][2];
b[0][0]=a[1][1]/d;
b[0][1]= -a[0][1]/d;
b[1][0]= -a[1][0]/d;
b[1][1]= a[0][0]/d;
for( int i=0; i<2;i++)
{
for( int j=0;j<2;j++)
{
System.out.print(b[i][j]+" ");
    }
System.out.println();
}
}
}
