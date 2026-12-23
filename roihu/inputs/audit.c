/* PM01 independent verification. C11, no external data, no floating point.
   The same arithmetic core runs locally via WebAssembly and on Linux via GCC.
   Each input bound and the data types are fixed for reproducibility. */
#ifndef __wasm__
#include <stdio.h>
#endif
#define N 2000000
typedef long long I;
typedef unsigned int U;
static U A[N+1], B[N+1], factor[N+1];
static unsigned char composite[4*N+1], nonsquarefree[N+1];
static int moduli[7]={1,3,5,7,9,11,13};
static int results[14][10];
static int failure[5];
static int fail(int what,int e,int n,int a,int b){
  failure[0]=what;failure[1]=e;failure[2]=n;failure[3]=a;failure[4]=b;return what;
}
int error_at(int i){return failure[i];}
int cell(int i,int j){return results[i][j];}
static int gcd(int a,int b){while(b){int r=a%b;a=b;b=r;}return a;}
static int expindex(int v,int e){
  int base=e==7?3:2;
  for(int j=0,x=1;j<e;j++,x=x*base%e)if(x==v)return j;
  return -1;
}
static int mag(int j){j%=5;return j<3?j:5-j;}
static int trial(int x){
  if(x<2)return 0;
  for(int d=2;d<=x/d;d++)if(x%d==0)return 0;
  return 1;
}
static int finite_check(void){
  int covered=0,comp=0;
  for(int e=7;e<=1365;e+=2){
    int ok=0;
    for(int k=2;k<=52 && !ok;k+=2){
      int n=k*e-1,p=4*n-e;
      if(!(p>n && trial(p)))continue;
      int f=n,w=0;
      for(int q=2;q<=f/q;q++)if(f%q==0){
        f/=q;w++;
        if(f%q==0){w=9;break;}
      }
      if(f>1)w++;
      if(w>4)continue;
      I square=(I)n*n;
      int a=0,b=0;
      for(int d=1;d<=n;d++)if(square%d==0){
        I x=square/d;
        a+=((d+n)%e==0);b+=((d+(I)p*n)%e==0);
        if(d<n){a+=((x+n)%e==0);b+=((x+(I)p*n)%e==0);}
      }
      if(a==2 && b==0){ok=1;comp+=w>1;}
    }
    if(!ok)return fail(1,e,0,0,0);
    covered++;
  }
  if(covered!=680||comp!=490)return fail(2,0,0,covered,comp);
  return 0;
}
static void prepare(void){
  composite[0]=composite[1]=1;
  for(int q=2;q<=4*N/q;q++)if(!composite[q]){
    for(int m=q*q;m<=4*N;m+=q)composite[m]=1;
    for(int m=q*q;m<=N;m+=q*q)nonsquarefree[m]=1;
    for(int m=q*q;m<=N;m+=q)if(!factor[m])factor[m]=q;
  }
}
/* Every d has a unique d=s*t^2 with s squarefree. d|n^2 iff st|n.
   Put i=st and n=ik. For unit n, e | d+n iff k=-t mod e.
   For B, complement d in n^2. The resulting condition is 4d=-1 mod e.
   Counts are built across all multiples, not by factoring each n. */
static void direct(int e){
  for(int j=0;j<=N;j++){A[j]=0;B[j]=0;}
  for(int s=1;s<=N;s++)if(!nonsquarefree[s]&&gcd(s,e)==1){
    for(int t=1,i=s;i<=N;t++,i+=s)if(gcd(t,e)==1){
      int k=e-t%e;
      for(int n=k*i;n<=N;n+=e*i)A[n]++;
      if((4LL*i*t+1)%e==0)for(int n=i;n<=N;n+=i)B[n]++;
    }
  }
}
static const int cosx[12]={2,0,1,0,-1,0,-2,0,-1,0,1,0};
static const int cosy[12]={0,1,0,0,0,-1,0,-1,0,0,0,1};
static const int freq[6]={0,6,4,3,2,1};
static const int table[7][7]={
  {-1,-1,-2,-6,-2,-12,0},{-1,3,4,-2,0,-4,-12},
  {-1,-1,4,2,4,-8,0},{-1,3,-2,-2,6,-4,0},
  {-1,-1,4,-6,4,0,0},{-1,3,4,-2,0,-4,12},{-1,-1,-2,2,-2,4,0}
};
/* Independently evaluate the paper rules. An additional divisor histogram
   checks the raw counts, using the original (uncomplemented) B target. */
static int inspect(int e,int n,int adm,int a,int b){
  int v=n,L=0,r0=0,minus=0,mpr=0,c=0,nr=0,o=0,one=0,two=0;
  int V=1,X=1,W=1,S=1,k=0,pcount=0,u=0,same=1,b0=0,x=1,y=0;
  I C[7]={1,1,1,1,1,1,0};
  int h[13]={0},z[13];h[1%e]=1;
  while(v>1){
    int q=factor[v]?(int)factor[v]:v,f=0;
    do{f++;v/=q;}while(v%q==0);
    int d=q%e;
    for(int i=0;i<e;i++)z[i]=0;
    for(int i=0;i<e;i++)if(h[i]){
      int t=i;
      for(int j=0;j<=2*f;j++){z[t]+=h[i];t=t*d%e;}
    }
    for(int i=0;i<e;i++)h[i]=z[i];
    if(e<7)continue;
    int j=expindex(d,e);
    if(j<0)return fail(3,e,n,d,j);
    L+=j*f;
    if(d==1)r0++;
    else if(d==e-1){minus+=f;mpr++;}
    else{
      nr++;c+=f;o+=d!=5 && d!=8;
      if(!one)one=d;else two=d;
    }
    if(e==7||e==9){
      int ord=6/gcd(j,6);
      if(ord==2)V*=2*f+1;
      if(ord==6)X*=2*f+1;
      if(ord==3){W*=2*f+1;S*=f%3==0?1:f%3==1?0:-1;}
    }
    if(e==11 && j){
      if(j%2)b0=j;
      if(j==5)V*=2*f+1;
      else{
        if(j%2){X*=2*f+1;pcount++;}
        else{
          /* Work on a C5 difference vector, not Fibonacci indices. */
          int m[5]={x+y,y,0,0,y},t[3]={0,0,0};
          for(int i=0;i<3;i++)for(int l=-f;l<=f;l++)t[i]+=m[(i+j*l+10*f)%5];
          x=t[0]-t[1];y=t[1]-t[2];
        }
        if(!k)u=mag(j);
        if(u!=mag(j)||f!=1)same=0;
        k++;
      }
    }
    if(e==13){
      for(int w=0;w<6;w++){
        int m=1,r=0;
        for(int i=1;i<=f;i++){int t=i*j*freq[w]%12;m+=cosx[t];r+=cosy[t];}
        if(w==5){I old=C[5];C[5]=old*m+3*C[6]*r;C[6]=old*r+C[6]*m;}
        else{if(r)return fail(4,e,n,r,w);C[w]*=m;}
      }
    }
  }
  int ra=(e-n%e)%e,rb=(int)((e-4LL*n*n%e)%e);
  if(a!=h[ra]||b!=h[rb])return fail(5,e,n,a,b);
  int predict=0;
  if(e==7||e==9){
    int j=(L+(e==7?1:5))%6;
    if(j==0)predict=V==1&&X==3&&S==-1;
    if(j==1||j==5)predict=W==1&&X==1&&V>1;
    if(j==2||j==4)predict=X==1&&S==1&&(W==1||V==3);
    if(adm && ((a==2&&b==0)!=(!composite[n]&&(n+1)%e==0)))return fail(6,e,n,a,b);
  }
  if(e==11){
    int ell=mag(L+7);
    if(V*X==3){int D[3]={x+y,y,0};predict=D[mag(b0)]>D[ell];}
    if(V*X>=5 && V>1){
      if(!k)predict=1;
      else if(same){
        if(k==3&&pcount==3&&V==3)predict=ell==u;
        else if(ell==mag(2*u))predict=(k<=2)||(k==4&&pcount==4&&V==3)||
               (k==3&&!pcount&&(V==7||V==11));
      }
    }
  }
  if(e==13){
    int row=(L+8)%12;if(row>6)row=12-row;
    I gap=0;for(int i=0;i<7;i++)gap+=C[i]*table[row][i];
    if(gap!=12LL*(a-2*b))return fail(7,e,n,a,b);
    predict=gap>0;
  }
  if(predict!=(a>2*b))return fail(8,e,n,a,b);
  if(e==11||e==13){
    if(two && two<one){int temp=one;one=two;two=temp;}
    int pair=nr==2&&c==2,zero=0,sharp=0;
    if(e==11){
      zero=minus?(!c||(c==1&&(one==2||one==4||one==7||one==9))):
           (pair&&((one==2&&two==5)||(one==6&&two==9)||(one==4&&two==7)));
      sharp=zero&&!r0&&(!minus||(mpr==1&&minus<=2));
    }else{
      zero=(!o&&(minus||c>=2))||(minus&&c==1&&(one==2||one==11))||
           (!minus&&pair&&((one==2&&two==6)||(one==7&&two==11)));
      sharp=zero&&!r0&&(minus?(mpr==1&&minus<=2&&c<=1):
           (pair||(nr==1&&c>=2&&c<=5)));
    }
    if(zero!=(a>0&&!b)||sharp!=(a==2&&!b))return fail(9,e,n,a,b);
  }
  return 0;
}
int run_audit(void){
  if(finite_check())return failure[0];
  prepare();
  for(int i=0;i<7;i++){
    int e=moduli[i];direct(e);
    for(int n=1;n<=N;n++)if(gcd(e,n)==1){
      int p=4*n-e,adm=p>=5&&!composite[p]&&n%p!=0;
      if(inspect(e,n,adm,(int)A[n],(int)B[n]))return failure[0];
      int *r=results[2*i+(n>N/2)];r[0]++;
      if(!adm)continue;
      r[1]++;r[2]+=A[n]>2*B[n];r[3]+=A[n]>0&&B[n]==0;
      r[4]+=A[n]==2&&B[n]==0;r[5]+=A[n]==2&&B[n]==0&&composite[n];
    }
    for(int j=0;j<6;j++)results[2*i+1][j]+=results[2*i][j];
  }
  return 0;
}
#ifndef __wasm__
int main(void){
  int status=run_audit();
  if(status){
    printf("FAIL check=%d e=%d n=%d a=%d b=%d\n",status,failure[1],failure[2],failure[3],failure[4]);
    return status;
  }
  puts("e,max_n,unit_inputs,admissible,failures,B_zero_failures,exact_2_0,composite_exact");
  for(int i=0;i<14;i++){
    printf("%d,%d",moduli[i/2],(i%2+1)*(N/2));
    for(int j=0;j<6;j++)printf(",%d",cell(i,j));
    puts("");
  }
  puts("PASS 680 finite witnesses and all local checks");
  return 0;
}
#endif
