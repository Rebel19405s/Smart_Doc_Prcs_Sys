#include<bits/stdc++.h>
using namespace std;

long long gcd(long long a, long long b) {
    if (b == 0) return a;
    return gcd(b, a % b);
}
long long modExp(long long base, long long exp, long long mod) {
    long long result = 1;
    base %= mod;

    while (exp > 0) {
        if (exp & 1) result = (result * base) % mod;
        base = (base * base) % mod;
        exp >>= 1;
    }
    return result;
}

// Extended Euclidean Algorithm to find modular inverse
long long modInverse(long long e, long long phi) {
    long long t = 0, newt = 1;
    long long r = phi, newr = e;

    while (newr != 0) {
        long long q = r / newr;

        long long temp = newt;
        newt = t - q * newt;
        t = temp;

        temp = newr;
        newr = r - q * newr;
        r = temp;
    }

    if (r > 1) return -1; // inverse doesn't exist
    if (t < 0) t += phi;

    return t;
}


int main(){
    long long p, q;

    cout<<"Enter the first prime number : ";
    cin>>p;
    cout<<"Enter the second prime number : ";
    cin>>q;

    long long n = p*q;
    long long phi = (p-1)*(q-1);
    long long e=-1;

    for(int i=2 ; i<phi ; i++){
        if (gcd(i, phi) == 1) {
            e=i;
            cout<<"e : "<<i<<endl;
            break;
        }
    }

    if(e==-1){
        cout << "Modular inverse doesn't exist.\n";
        return 0;
    }
    long long d = modInverse(e,phi);
    if (d == -1) {
        cout << "Modular inverse doesn't exist.\n";
        return 0;
    }

    cout << "\nPublic Key (e, n): (" << e << ", " << n << ")";
    cout << "\nPrivate Key (d, n): (" << d << ", " << n << ")\n";

    long long message;
    cout << "\nEnter message (integer < " << n << "): ";
    cin >> message;
    // Encryption
    long long cipher = modExp(message, e, n);
    cout << "Encrypted Cipher: " << cipher << endl;

    // Decryption
    long long decrypted = modExp(cipher, d, n);
    cout << "Decrypted Message: " << decrypted << endl;

    return 0;

}