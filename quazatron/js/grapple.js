// The grapple board: 2 sides x 12 rows x 4 cells, each cell = [piece, colour]. Checked against the running game.
const LEFT=0x16,RIGHT=0x11,OFF=0x10;            // 0x80 added = no wire here
function makeBoard(rnd){                        // rnd() gives 0..255
  const m=[];for(let i=0;i<96;i++)m.push(6,OFF);
  for(const side of[0,1]){
    const base=side?96:0,B=side?RIGHT:LEFT,O=side?LEFT:RIGHT,C=B|128,set=(p,t,c)=>{m[p]=t;m[p+1]=c;};
    const split=p=>{set(p,1,B);set(p+8,2,C);if(m[p+10]===6)set(p+10,0,0x90);if(m[p+14]===6)m[p+14]=5;m[p+15]=C;set(p+16,3,B);};
    const join=p=>{set(p,1,C);if(m[p+6]===6)m[p+6]=5;m[p+7]=C;set(p+8,2,B);set(p+16,3,C);set(p+18,0,0x90);};
    for(let row=0;row<12;row++)for(const col of[1,2]){
      const p=base+row*8+col*2,t=m[p],room=row<=9;
      if(t===6){const r=rnd()&15;
        if(r===0)set(p,7,B);
        else if(r===1){if(room&&![1,2,3].includes(m[p-2])){set(p-2,5,C);split(p);}}
        else if(r===2){if(room&&![1,2,3].includes(m[p+2])){set(p+2,0,0x90);join(p);}}
        else if(r===3){if(col===2)set(p,4,O);}
        else if(r===4){if(col===2)set(p,5,C);}
      }else if(t===0){if((rnd()&15)===0&&room)split(p);else set(p+2,0,0x90);}
      else if(t===5){if((rnd()&15)===0&&room)join(p);}
    }
  }
  return m;
}
// let the current of one side flow once. side 0 = left, 1 = right
function flow(m,lamps,side,tick,time){
  const base=side?96:0,B=side?RIGHT:LEFT,O=side?LEFT:RIGHT;
  for(let col=0;col<3;col++)for(let row=0;row<12;row++){
    const p=base+8*row+2*col;let t=m[p],sig;
    if(t>=16){let on=true;if(!time||!(tick&7)){t-=16;m[p]=t;if(!(t&0xF0)){m[p]=6;m[p+1]=OFF;on=false;}}sig=on?B:OFF;}
    else{if(m[p+1]>=128)continue;sig=m[p+1];if(t===2&&m[p-7]!==0x90&&m[p+9]!==0x90)sig=m[p+9]&127;}
    const q=p+2,n=m[q],keep=k=>m[k]=m[k]&128|sig;
    if(n===2){keep(q-7);keep(q+9);}else if(n===4)m[q+1]=sig===OFF?OFF:O;else if(n===7){if(sig!==OFF)m[q+1]=sig;}else keep(q+1);
  }
  for(let row=0;row<12;row++){const v=m[base+8*row+7]&127;if(v!==OFF)lamps[row]=v;}
}
