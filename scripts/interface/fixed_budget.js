// The shortest decimal of a finite binary64 number has at most 324
// fractional places. Use this scale only once for fixed inputs, never
// in the Monte Carlo loop. Products have twice as many places.
function decimalUnits(n){
 const [mantissa,exp="0"]=String(n).split("e"),[whole,part=""]=mantissa.split(".");
 return BigInt(whole+part)*10n**BigInt(324+Number(exp)-part.length);
}
function fixedBudget(inputs){
 if(inputs.some(([lo,,hi])=>lo!==hi))return null;
 const [q,p,v,f]=inputs.map(([x])=>decimalUnits(x));
 return q*(p-v)-f*decimalUnits(1);
}
function fixedNumber(v){return v===null?null:Number(String(v)+"e-648");}
