#pragma once
#include "scene.hpp"
void Scene::paint(const Shot& cut,int f,int fps){
    const auto &id=cut.slug;
    float u=cut.progress(f);
    if(id=="black"){view.lens.w=-1;return;}
    if(fps==24){clash(cut,f);return;}
    view.middle=vec(O,cut.drive);view.trim=cut.trim;
    const float beat=f*30.f/fps;
    const float start=std::round(cut.frame*30.f/fps);
    if(start<470)first(id,beat,u);
    else if(start<875||id=="wake"||id=="volley"||id=="ram"||id=="rift")channel(id,beat,u);
    else if((start>=1293&&start<1413)||id=="evade"||start>=1924)finale(id,beat,u);
    else duel(id,beat,u);
    float range=id=="visor"||id=="seal"||id=="grip"||id=="knuckle"?.24f:2.6f;
    if(id!="under"&&id!="sink")drift(eye+look*range*1.31f,V{1.42f,.9f,.83f}*range,range*.39f,162);
    inkPass(f);
    if(view.cage.w>.001f)drawCage();
    if(view.cage.w<-.001f)drawFilm();
}
