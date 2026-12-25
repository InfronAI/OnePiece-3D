// Native 60 Hz exposures, shared by both cuts. Independent thresholds
// compensate for the different silhouettes of the two animation sources.
struct Exposure {
    int frame,polarity;
    float render,anime,tint,weight,target;
};
static std::vector<Exposure> loadExposures(){
    std::vector<Exposure> result;
    const char* custom=getenv("STRAIT_EXPOSURE");
    std::ifstream in(custom?custom:"film/impacts.csv");
    if(!in)throw std::runtime_error("No impact sheet");
    std::string line;
    std::getline(in,line);
    while(std::getline(in,line)){
        if(line.empty())continue;
        for(char &c:line)if(c==',')c=' ';
        std::stringstream row(line);
        Exposure q;
        row>>q.frame>>q.polarity>>q.render>>q.anime>>q.tint>>q.weight>>q.target;
        if(!row||q.render<=0||q.weight<0||q.weight>1||abs(q.polarity)!=1)
            throw std::runtime_error("Malformed exposure");
        result.push_back(q);
    }
    return result;
}
void inkPass(int frame){
    static const auto table=loadExposures();
    for(auto &q:table)if(q.frame==frame){
        view.fx.y=q.polarity;view.exposure.y=q.render;view.exposure.z=q.tint;
        view.trim.w=q.weight;
        break;
    }
    if(frame>=4311)view.exposure.w=frame==4311?.387f:frame==4312?.314f:.703f;
}
