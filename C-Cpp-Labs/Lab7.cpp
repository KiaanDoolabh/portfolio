#include <cstdlib>
#include <iostream>
using namespace std;
int main() {
int rows=2;
int cols=3;
int a[rows][cols]={ {1,2,3}, {4,5,6} };
int b[3][2];
for(int i=0;i<2;i++){
for(int j=0;j<3;j++){
b[i][j]=a[1-i][j];
}
}
for(int i=0; i<3;i++){
for(int j=0;j<2;j++){
cout<<b[j][i]<<" ";
}
cout<<endl;
}

   return 0;
}
