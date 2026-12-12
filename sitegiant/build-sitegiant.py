import re
src=open('/home/claude/kilangbuatbaju-website/index.html').read()
css=re.search(r'<style>(.*?)</style>',src,re.S).group(1)
body=re.search(r'<body>(.*?)<script>',src,re.S).group(1)
js=re.search(r'<script>(.*?)</script>',src,re.S).group(1)
CDN='https://cdn.jsdelivr.net/gh/kimyrastyle-cpu/kilangbuatbaju-website@main/'
P='#kbb'
def scope_sel(sel):
    out=[]
    for s in sel.split(','):
        s=s.strip()
        if not s: continue
        if s in(':root','html','body'): out.append(P)
        elif s.startswith('html'): out.append(P+s[4:])
        elif s=='*': out.append(P+', '+P+' *')
        else: out.append(P+' '+s)
    return ','.join(out)
def scope(block):
    res='';i=0
    while i<len(block):
        j=block.find('{',i)
        if j<0: res+=block[i:];break
        head=block[i:j].strip()
        # find matching brace
        d=0;k=j
        while True:
            if block[k]=='{':d+=1
            elif block[k]=='}':
                d-=1
                if d==0:break
            k+=1
        inner=block[j+1:k]
        if head.startswith('@media'): res+=head+'{'+scope(inner)+'}\n'
        elif head.startswith('@'): res+=head+'{'+inner+'}\n'
        else: res+=scope_sel(head)+'{'+inner+'}\n'
        i=k+1
    return res
css=re.sub(r'/\*.*?\*/','',css,flags=re.S)
sc=scope(css)
sc=sc.replace('url(img/',f'url({CDN}img/')
# our fixed header would clash with SiteGiant's own header: make it static
sc+='\n#kbb{font-size:16px;line-height:1.6;background:var(--bg);color:var(--text);overflow-x:hidden}\n#kbb h1,#kbb h2,#kbb h3,#kbb h4,#kbb p,#kbb li,#kbb summary,#kbb button,#kbb input,#kbb select,#kbb textarea,#kbb label,#kbb dt,#kbb dd,#kbb blockquote{font-family:Inter,system-ui,sans-serif;color:inherit}\n#kbb img{max-width:100%;height:auto}\n#kbb ul{padding:0;margin:0}\n#kbb a{color:inherit}\n'
body=body.replace('src="img/',f'src="{CDN}img/')
# drop our own top nav (SiteGiant already has a header) 



js=js.replace("document.querySelectorAll('a.wa')","document.querySelectorAll('#kbb a.wa')").replace("document.querySelectorAll('.reveal')","document.querySelectorAll('#kbb .reveal')")
place='''(function(){
  var HIDE=['page-wrapper','StyledHeadlineRotatorDiv','chat-container'];
  function onOurPage(){ return /^\\/(pages\\/korporat\\/?)?$/i.test(location.pathname); }
  function place(){
    var k=document.getElementById('kbb'); if(!k) return;
    var on=onOurPage();
    if(on){
      if(k.parentNode!==document.body || k.nextElementSibling!==document.getElementById('page-wrapper')){
        var pw=document.getElementById('page-wrapper');
        if(pw){ document.body.insertBefore(k,pw); }
      }
      HIDE.forEach(function(id){ var e=document.getElementById(id); if(e && e.style.display!=='none') e.style.display='none'; });
      if(k.style.display==='none') k.style.display='';
      if(!document.body.classList.contains('kbb-on')) document.body.classList.add('kbb-on');
      if(document.title!==TITLE) document.title=TITLE;
      document.querySelectorAll('[class*="PopupManagerModal"]').forEach(function(m){ var r=m.closest('.ant-modal-root'); if(r && r.style.display!=='none') r.style.display='none'; });
      if(document.body.style.overflow==='hidden') document.body.style.overflow='';
    } else {
      if(k.style.display!=='none') k.style.display='none';
      if(document.body.classList.contains('kbb-on')) document.body.classList.remove('kbb-on');
      HIDE.forEach(function(id){ var e=document.getElementById(id); if(e && e.style.display==='none') e.style.display=''; });
    }
  }
  var TITLE='KILANGBUATBAJU.COM | Kilang Pakaian Korporat In-House';
  place();
  new MutationObserver(place).observe(document.body,{childList:true,subtree:true});
})();'''
out=f'''<!-- KILANGBUATBAJU.COM korporat page: start -->
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
body.kbb-on #page-wrapper,body.kbb-on #StyledHeadlineRotatorDiv,body.kbb-on #chat-container,body.kbb-on .ant-modal-root{{display:none!important}}
body.kbb-on{{overflow:auto!important;margin:0!important;padding:0!important;background:#0a0a0a}}
{sc}
</style>
<div id="kbb" style="display:none">
{body.strip()}
</div>
<script>
(function(){{
{js.strip()}
}})();
{place}
</script>
<!-- KILANGBUATBAJU.COM korporat page: end -->
'''
open('kbb-sitegiant.html','w').write(out)
# test harness simulating a host page
open('test.html','w').write('<!DOCTYPE html><html><head><meta name=viewport content="width=device-width,initial-scale=1"><style>body{margin:0;font-family:Arial;color:#333;background:#fff} header.site{height:70px;background:#eee;display:flex;align-items:center;padding:0 20px} a{color:blue} h1,h2,h3{font-family:Georgia;color:#222;margin:20px 0} ul{padding-left:40px}</style></head><body><header class=site>SITEGIANT HEADER</header>'+out+'<footer style="padding:30px;background:#eee">SITEGIANT FOOTER</footer></body></html>')
print(len(out))
