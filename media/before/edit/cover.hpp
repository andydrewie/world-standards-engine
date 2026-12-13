// Public key art. Match the hero pen to the plant in camera, with type space left.
namespace cover {
void shot(bool P,bool alt){
 using namespace edit;
 if(!alt){
  nib::desk();nib::sheet(false);
  size_t a=faces.size();terrain::shot(0,5.04,P,false);
  stage(a,{-4.9,-10.3,-2.336},7.,-.47);
  a=faces.size();nib::Pen({0,0,0},.43,.966,.756).draw();
  stage(a,{-.87,-1.57,1.74},1.74);
  V at={P?-.44:-3.48,-1.42,P?1.32:.952};
  look(at,P?5.66:9.68,P,.62,.2,13);
 }else{
  box({0,0,-.42},{40,40,.68},bottom);
  size_t a=faces.size();nib::sheet(false);stage(a,{1.59,-.67,0},1,.43);
  a=faces.size();plant(1.63,{0,0,.15},.493);
  stage(a,{1.67,-.59,.07},1,.43);
  a=faces.size();nib::Pen({0,0,0},.478,1.03,.73).draw();
  stage(a,{1.74,.024,1.53},1.85);
  V at={P?1.156:-.321,-.58,P?1.7:1.136};
  look(at,P?6.61:10.55,P,.59,.225,15);
 }
}
}
