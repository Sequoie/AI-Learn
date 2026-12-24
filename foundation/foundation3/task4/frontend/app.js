const base = '/api/tasks'
async function request(path, method = 'GET', body) {
  const res = await fetch(base + path, {
    method, headers: body ? {'Content-Type':'application/json'} : {},
    body: body ? JSON.stringify(body) : undefined
  })
  const data = await res.json()
  if (!res.ok) throw new Error(typeof data.detail === 'string' ? data.detail : '请检查输入的内容和长度')
  return data
}
Vue.createApp({
  data: () => ({
    date: new Date().toLocaleDateString('zh-CN',{month:'long',day:'numeric',weekday:'long'}),
    scopes:{all:'全部',pending:'待办',done:'已完成'}, status:'all', q:'', tag:'',
    counts:{all:0,pending:0,done:0}, items:[], tags:[], page:1, size:6, total:0,
    seq:0, timer:null, loading:true, busy:false, error:'', problem:'',
    mode:'edit', draft:{title:'',tag:''}, action:'finish'
  }),
  computed:{
    pages(){return Math.max(1,Math.ceil(this.total/this.size))},
    suggestions(){return [...new Set(['学习','生活','紧急',...this.tags])]},
    actions(){
      return [
        {key:'finish',text:'完成全部待办',count:this.counts.pending},
        {key:'restore',text:'已完成全部改为待办',count:this.counts.done},
        ...['done','pending','all'].map(key=>({key,text:'删除'+this.scopes[key]+'任务',count:this.counts[key]}))
      ]
    },
    chosen(){return this.actions.find(a=>a.key===this.action)},
    danger(){return this.mode==='remove'||(this.mode==='batch' && this.action in this.scopes)},
    heading(){return this.mode==='batch'?'批量操作':this.mode==='remove'?'删除任务':this.draft.id?'编辑任务':'新建任务'}
  },
  mounted(){this.load()},
  methods:{
    async load(){
      const seq=++this.seq
      this.loading=true
      this.error=''
      const {status,q,tag,page,size}=this
      try {
        const data=await request('?'+new URLSearchParams({status,q,tag,page,size}))
        if(seq!==this.seq)return
        Object.assign(this,data)
        if(tag&&!data.tags.includes(tag)){this.tag='';return this.resetPage()}
        if(page>this.pages){this.page=this.pages;return this.load()}
      } catch(e){if(seq===this.seq)this.error=e.message}
      finally {if(seq===this.seq)this.loading=false}
    },
    search(){clearTimeout(this.timer);this.seq++;this.timer=setTimeout(()=>this.resetPage(),200)},
    resetPage(){clearTimeout(this.timer);this.page=1;return this.load()},
    selectStatus(key){this.status=key;return this.resetPage()},
    clear(){this.tag='';this.q='';return this.selectStatus('all')},
    move(n){this.page+=n;this.load()},
    open(mode){this.mode=mode;this.problem='';this.$refs.dialog.showModal()},
    edit(item){this.draft=item?{...item}:{title:'',tag:''};this.open('edit');this.$nextTick(()=>this.$refs.name.focus())},
    confirmOne(item){this.draft={...item};this.open('remove')},
    openBatch(){this.action=this.counts.pending?'finish':'restore';this.open('batch')},
    async toggle(item,event){
      event.target.checked=item.done
      if(this.busy)return
      this.busy=true
      try{await request('/'+item.id,'PATCH',{done:!item.done});await this.load()}
      catch(e){this.error=e.message}
      finally{this.busy=false}
    },
    async submit(){
      if(this.busy)return
      this.busy=true
      this.problem=''
      const {id,title,tag}=this.draft
      try {
        if(this.mode==='edit')await request(id?'/'+id:'',id?'PATCH':'POST',{title,tag})
        else if(this.mode==='remove')await request('/'+id,'DELETE')
        else if(this.danger)await request('?status='+this.action,'DELETE')
        else await request('','PATCH',{done:this.action==='finish'})
        this.$refs.dialog.close()
        if(this.mode==='edit'&&!id)await this.clear()
        else await this.load()
      }catch(e){this.problem=e.message}
      finally{this.busy=false}
    }
  }
}).mount('#app')
