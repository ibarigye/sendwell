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
js = '''<script>(function(){var f=document.querySelector('form[data-preview]');if(!f)return;f.addEventListener('submit',function(e){e.preventDefault();var h=f.querySelector('.hint');h.textContent='This is a preview, so the request was not sent. Ask Ibari for a demo.';h.setAttribute('role','status')})})()</script></body>'''
s = s.replace('</body>', js, 1)
left = re.findall(r'(?:href|src|action)="/[^"]*"', s)
if left: sys.exit('Server links left: ' + ', '.join(left))
open('index.html', 'w').write(s)
print('index.html rebuilt')
