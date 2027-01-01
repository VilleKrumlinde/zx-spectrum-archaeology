// Replays the steps with which the game drew a street. A step: a dot, a run to the left or right, or a curtain.
function streetSteps(k){const d=unb64(TE.street[k]),o=[];for(let i=0;i<d.length;){const K='PLRC'[d[i+1]>>6],a=d[i]|(d[i+1]&63)<<8;o.push([K,a,d[i+2],K==='P'?0:d[i+3]]);i+=K==='P'?3:4;}return o;}
function guard(){const b=new Uint8Array(3200);for(let y=0;y<100;y++)for(let x=0;x<32;x++)if(x<2||x>29||y>96)b[y*32+x]=255;return b;}
function drawSteps(b,o,n,stop=true){
  const out=a=>(a&31)<2||(a&31)>29;
  for(let i=0;i<n&&i<o.length;i++){let[k,a,m,p]=o[i];
    if(k==='P')b[a]|=m;
    else if(k==='C'){let d=m;while(d&&a+32<3104){a+=32;const v=b[a];b[a]|=d&p;p=(p<<1|p>>7)&255;if(stop)d&=~v;}}
    else{const s=k==='L'?-1:1;b[a]|=m;let c=m;for(;;){
      c=s<0?(c<<1|c>>7)&255:(c>>1|c<<7)&255;
      if(s<0?c&1:c&128){a+=s;if(stop)while(b[a]===0){b[a]=p;a+=s;}}
      if(stop?b[a]&c:out(a))break;b[a]|=p&c;}}
  }return b;
}
// The sky: colours for the top four rows of cells, and cells turned inside out where a roof line runs through
function sky(b){
  const at=new Uint8Array(28*12).fill(0x38);
  for(let c=0;c<28;c++){const p=c+2;let k=0,C=0;if(b[p]===255)continue;
    if(b[p]===0){let found=false;while(k<4){const L=[];for(let i=0;i<8;i++)L.push(b[p+32*(8*k+1+i)]);if(L.slice(0,7).some(v=>v)){found=true;break;}at[k*28+c]=8;k++;if(L[7]){C=L[7];found=true;break;}}if(!found||k>=4)continue;}
    else C=b[p];
    while(k<4){const q=p+32*(8*k+1);if((C|b[q])===255)break;for(let i=0;i<8;i++){C|=b[q+32*i];b[q+32*i]^=C;}at[k*28+c]=15;k++;if(C===255)break;}
  }return at;
}
function paintStreet(c,b,at,S){
  for(let y=0;y<96;y++)for(let x=0;x<28;x++){const a=at?at[(y>>3)*28+x]:0x38,ink=a&7?'#dcdcdc':'#111',pap=a>>3===7?'#dcdcdc':'#2440e0',v=b[(y+1)*32+x+2];
    c.fillStyle=pap;c.fillRect(x*8*S,y*S,8*S,S);c.fillStyle=ink;
    for(let i=0;i<8;i++)if(v>>7-i&1){let j=i;while(j<7&&v>>6-j&1)j++;c.fillRect((x*8+i)*S,y*S,(j-i+1)*S,S);i=j;}}
}
