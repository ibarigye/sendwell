#!/usr/bin/env python3
"""Rebuild index.html for the demo site from the local Sendwell front page.
Usage: python3 build-front.py [http://127.0.0.1:3100]   (run from this folder, app running, signed out)"""
import re, sys, urllib.request

base = sys.argv[1] if len(sys.argv) > 1 else 'http://127.0.0.1:3100'
s = urllib.request.urlopen(base + '/').read().decode('utf-8')
for name in ('approve.jpg', 'ipad.webp', 'iphone.webp', 'macbook.webp', 'reader.jpg', 'team.jpg'):
    open('front/' + name, 'wb').write(urllib.request.urlopen(base + '/front/' + name).read())
# Each picture carries a version from its own bytes, so a changed picture is never served from an old cache.
import hashlib
ver = lambda n: hashlib.sha256(open('front/' + n, 'rb').read()).hexdigest()[:8]
s = re.sub(r'src="/front/([^"?]+)\?v=[^"]*"', lambda m: 'src="front/%s?v=%s"' % (m[1], ver(m[1])), s)
s = s.replace('href="/favicon.svg"', 'href="favicon.svg"')
SITE = 'https://gosendwell.com/'
s = s.replace(base + '/front/share.jpg', SITE + 'share.jpg').replace(base + '/', SITE)
s = s.replace('href="/apple-touch-icon.png"', 'href="apple-touch-icon.png"')
s = s.replace('href="/favicon-32.png"', 'href="favicon-32.png"')
s = s.replace('<a class="btn secondary" href="/login">Sign In</a>', '<a class="btn secondary" href="signin.html">Try the App</a>')
s = s.replace('<p class="muted">Already using Sendwell? <a href="/login">Sign in</a>.</p>', '<p class="muted">Want to look around first? <a href="signin.html">Try the app</a>.</p>')
s = s.replace('href="/login"', 'href="signin.html"')
s = s.replace('href="/"', 'href="#main"')
s = s.replace('action="/demo#demo"', 'action="#demo" data-preview')
s = s.replace('action="/login"', 'action="#"')
# Open to search engines and AI search (the demo app pages stay noindex).
LD = {"@context": "https://schema.org", "@graph": [
  {"@type": "Organization", "@id": SITE + "#org", "name": "Sendwell", "url": SITE, "logo": SITE + "apple-touch-icon.png"},
  {"@type": "WebSite", "@id": SITE + "#site", "name": "Sendwell", "url": SITE, "publisher": {"@id": SITE + "#org"}},
  {"@type": "SoftwareApplication", "name": "Sendwell", "url": SITE, "applicationCategory": "BusinessApplication", "operatingSystem": "Web",
   "description": "Bulk email campaigns for banks and other large senders, sent from your own servers and your own domain, with four-eyes approval, domain warm-up, one-click unsubscribe and reports that count real people only.",
   "publisher": {"@id": SITE + "#org"}, "image": SITE + "share.jpg"}]}
import json
head = '<link rel="canonical" href="' + SITE + '"><script type="application/ld+json">' + json.dumps(LD, separators=(',', ':')) + '</script>'
s = s.replace('</title>', '</title>' + head, 1)
# Demo requests go to the owner's inbox through Web3Forms. FORM_CODE is the access key Web3Forms gives in place
# of the address, so the address never appears on the page. Empty = the form says it can't send yet.
FORM_CODE = '52335926-bb12-417a-a0d5-066e2724735b'
s = s.replace('Only used to reply to you. No mailing list.', 'Only used to reply to you. No mailing list. Delivered by Web3Forms.')
js = '''<script>(function(){var CODE='%s',f=document.querySelector('form[data-preview]');if(!f)return;
var h=f.querySelector('.hint'),b=f.querySelector('button'),label=b.textContent,busy=false;h.setAttribute('role','status');
function say(t){h.textContent=t}
f.addEventListener('submit',function(e){e.preventDefault();if(busy)return;
if(!CODE){say('Demo requests can\\u2019t be sent from this page yet. Please try again soon.');return}
if(f.website.value){say('Request sent. Expect a reply by email.');return}
busy=true;b.disabled=true;b.textContent='Sending\\u2026';say('Sending your request. This can take a moment.');
var v=function(n){return f.elements[n].value.trim()},ok=false;
var stop=new AbortController(),t=setTimeout(function(){stop.abort()},30000);
fetch('https://api.web3forms.com/submit',{method:'POST',signal:stop.signal,headers:{'Content-Type':'application/json',Accept:'application/json'},
body:JSON.stringify({access_key:CODE,from_name:'Sendwell website',name:v('name'),organisation:v('company')||'Not given',email:v('email'),message:v('message')||'Not given',subject:'Sendwell demo request: '+(v('company')||v('name'))})})
.then(function(r){return r.json()}).then(function(d){ok=d.success===true}).catch(function(){})
.then(function(){clearTimeout(t);busy=false;b.disabled=false;b.textContent=label;
if(ok){f.reset();say('Request sent. Expect a reply by email.')}else say('The request wasn\\u2019t confirmed as sent. Check your connection and try again.')})})})()</script></body>''' % FORM_CODE
s = s.replace('</body>', js, 1)
left = re.findall(r'(?:href|src|action)="/[^"]*"', s)
if left: sys.exit('Server links left: ' + ', '.join(left))
foot = '<a href="signin.html">Sign In</a></nav>\n<p class="ffoot-tag">'
if s.count(foot) != 1: sys.exit('Footer changed: privacy link not added')
s = s.replace(foot, foot.replace('</nav>', '<a href="privacy.html">Privacy</a></nav>'))
open('index.html', 'w').write(s)

# The privacy page: same head, menu and footer as the front page. Keep it true to what the site really does.
PRIVACY = [
  ('What we collect', 'When you request a demo, we get your name, organisation, work email and message.'),
  ('Why we collect it', 'Only to reply to you and arrange the demo. There is no mailing list, and we never sell your details.'),
  ('Who handles it', 'Web3Forms delivers the form to our email inbox. GitHub hosts this website and may log visitors\u2019 internet addresses for security. These companies may handle data outside Rwanda.'),
  ('How long we keep it', 'Up to 12 months after our last contact with you. Then we delete it.'),
  ('Cookies', 'This site has no advertising or tracking cookies. Your browser only remembers display choices, such as light or dark.'),
  ('Your rights', 'You can ask to see, correct or delete your details at any time. Send a message through the <a href="index.html#demo">demo form</a>.'),
]
h = s[:s.index('</head>')]
h = re.sub(r'<title>.*?</title>', '<title>Privacy \u00b7 Sendwell</title>', h, count=1)
h = re.sub(r'<script type="application/ld\+json">.*?</script>', '', h)
h = h.replace('<link rel="canonical" href="' + SITE + '">', '<link rel="canonical" href="' + SITE + 'privacy.html">')
h = re.sub(r'(<meta name="description" content=")[^"]*', r'\1What Sendwell does with the details you send through this website.', h)
h = re.sub(r'(<meta property="og:title" content=")[^"]*', '\\1Privacy \u00b7 Sendwell', h)
h = re.sub(r'(<meta property="og:url" content=")[^"]*', r'\1' + SITE + 'privacy.html', h)
h += ('<style>.legal{max-width:720px;margin:0 auto;padding:64px 32px 96px}.legal h1{font-size:var(--fs-display);line-height:1.1;letter-spacing:-.03em;margin:0 0 12px}'
      '.legal .lede{margin:0 0 40px;color:var(--text2);font-size:var(--fs-title3);line-height:1.4}.legal h2{font-size:var(--fs-title3);margin:32px 0 8px}'
      '.legal p{font-size:var(--fs-headline);line-height:1.55;color:var(--text2);margin:0;text-wrap:pretty}.legal .date{margin-top:40px;font-size:var(--fs-footnote);color:var(--text3)}'
      '@media (max-width:760px){.legal{padding:40px 20px 72px}.legal h1{font-size:var(--fs-large)}}</style>')
home = lambda x: re.sub(r'href="#(?!main)', 'href="index.html#', x).replace('href="#main" aria-label', 'href="index.html" aria-label').replace('class="fmark" href="#main"', 'class="fmark" href="index.html"')
top = home(s[s.index('<body'):s.index('<canvas class="plane3d"')])
foot = home(s[s.index('<footer'):s.index('</footer>') + 9])
body = ''.join('<h2>%s</h2><p>%s</p>' % x for x in PRIVACY)
look = re.findall(r'<script[^>]*>(?:(?!</script>).)*data-look-toggle(?:(?!</script>).)*</script>', s[s.index('</footer>'):], flags=re.S)
open('privacy.html', 'w').write(h + '</head>' + top + '<main id="main" class="legal"><h1>Privacy</h1><p class="lede">We use your details to reply to you, and nothing else.</p>' + body
  + '<p class="date">Last updated 17 December 2026</p></main>' + foot + ''.join(look) + '</body></html>')
print('index.html rebuilt')
