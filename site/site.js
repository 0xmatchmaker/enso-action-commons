'use strict'
const english = document.documentElement.lang === 'en'
const copy = document.querySelector('#prompt button')
copy.hidden = false
copy.onclick = async () => {
  const prompt = document.getElementById('request')
  try {
    await navigator.clipboard.writeText(prompt.textContent)
    copy.textContent = english ? 'Copied ✓' : '已复制 ✓'
  } catch {
    const range = document.createRange()
    range.selectNodeContents(prompt)
    const selection = getSelection()
    selection.removeAllRanges()
    selection.addRange(range)
    copy.textContent = english ? 'Select and copy' : '请手动复制'
  }
}
const langLink = document.getElementById('lang')
function keepSection() {
  langLink.hash = ['#path','#join','#prompt','#mission'].includes(location.hash) ? location.hash : ''
}
keepSection()
window.addEventListener('hashchange',keepSection)

// Orthographic projection of the repository's NASA Blue Marble texture.
// Paths are an illustration of communication, not meteorological observations.
// The first paint uses a cached frame of this canvas. Render from the original
// texture only if the browser could not load the compact WebP version.
const network = document.getElementById('network')
function fallback() {
  const canvas = document.createElement('canvas')
  canvas.width = canvas.height = 1240
  canvas.setAttribute('aria-hidden','true')
  network.replaceWith(canvas)
  const image = new Image()
  image.onload = () => globe(image)
  image.src = 'blue-marble.jpg'
}
if (network && network.complete && !network.naturalWidth) fallback()
else if (network) network.onerror = fallback

function globe(image) {
  const canvas = document.querySelector('canvas')
  const ctx = canvas.getContext('2d')
  const side = canvas.width, R = 445, pi = Math.PI, rad = pi / 180
  const cx = side / 2, cy = cx - 16
  const center = 113, tilt = 21 * rad, cos = Math.cos(tilt), sin = Math.sin(tilt)
  const buffer = document.createElement('canvas')
  const w = buffer.width = image.width, h = buffer.height = image.height
  const scratch = buffer.getContext('2d')
  scratch.drawImage(image,0,0)
  const pixels = scratch.getImageData(0,0,w,h).data
  const sphere = ctx.createImageData(2*R,2*R)
  for (let j=-R; j<R; j++) {
    for (let i=-R; i<R; i++) {
      const x=i/R, y=-j/R, a=1-x*x-y*y
      if (a<=0) continue
      const z=Math.sqrt(a)
      const lon=Math.atan2(x,z*cos-y*sin)/rad+center
      const lat=Math.asin(Math.min(1,y*cos+z*sin))/rad
      const u=Math.floor(((lon+540)%360)/360*w)
      const v=Math.min(h-1,Math.floor((90-lat)/180*h))
      const p=(v*w+u)*4, d=((j+R)*2*R+i+R)*4
      const r=pixels[p], g=pixels[p+1], b=pixels[p+2]
      const light=Math.max(.16,.52+.43*y-.49*x+.28*z)
      const edge=(1-z)**3, land=(r*.32+g*.55+b*.13)*light
      sphere.data[d]=5+.64*land+45*edge
      sphere.data[d+1]=22+.87*land+.36*b*light+121*edge
      sphere.data[d+2]=33+.65*land+.66*b*light+150*edge
      sphere.data[d+3]=255
    }
  }
  ctx.putImageData(sphere,cx-R,cy-R)
  ctx.translate(cx,cy)
  const halo=ctx.createRadialGradient(0,0,R-1,0,0,R+130)
  halo.addColorStop(0,'#6ae5ff91')
  halo.addColorStop(.1,'#379ed84a')
  halo.addColorStop(.4,'#1f6fa521')
  halo.addColorStop(1,'#18608800')
  ctx.fillStyle=halo
  ctx.beginPath()
  ctx.arc(0,0,R+130,0,2*pi)
  ctx.arc(0,0,R-1,0,2*pi,true)
  ctx.fill()
  ctx.lineWidth=1
  function project(lon,lat) {
    const l=(lon-center)*rad, p=lat*rad, c=Math.cos(p), s=Math.sin(p)
    return [R*c*Math.sin(l),R*(c*Math.cos(l)*sin-s*cos),s*sin+c*Math.cos(l)*cos]
  }
  function gridLine(fn) {
    ctx.beginPath()
    let visible=false
    for(let i=-180;i<=180;i++) {
      const [x,y,z]=fn(i)
      if(z>0) visible ? ctx.lineTo(x,y) : ctx.moveTo(x,y)
      visible=z>0
    }
    ctx.stroke()
  }
  ctx.strokeStyle='#bfe9ee30'
  for(let k=-75;k<90;k+=15) gridLine(i=>project(i,k))
  for(let k=-180;k<180;k+=15) gridLine(i=>project(k,i/2))
  for (let i=0;i<360;i+=2) {
    ctx.rotate(rad*2)
    ctx.fillStyle=i%10?'#91c1cc66':'#91c1ccaa'
    ctx.fillRect(0,R+36,1.5,i%10?4:13)
  }
  function orbit(angle,width,height) {
    ctx.beginPath()
    ctx.ellipse(0,0,width,height,angle,0,2*pi)
    ctx.strokeStyle='#b7dce55c'
    ctx.lineWidth=1.4
    ctx.stroke()
  }
  orbit(-.38,607,327)
  orbit(.58,551,400)
  const cities=[[121,31],[140,36],[104,1],[77,28],[151,-34],[37,-1],[55,25],[107,-6],
    [126,38],[105,47],[135,-24],[100,14],[171,-16],[80,7],[67,51],[90,24],[144,60],[38,55]]
  const points=cities.map(c=>project(...c))
  const links=[[0,1],[0,2],[0,3],[0,4],[0,9],[0,15],[0,16],[2,4],[2,7],[2,5],[2,6],[2,12],[3,5],[3,6],[3,11],[3,14],[4,1],[4,10],[4,12],[6,17],[9,17],[1,8],[11,13],[9,14],[1,16],[5,7]]
  function dot(x,y,size,color) {
    ctx.fillStyle=color
    ctx.beginPath()
    ctx.arc(x,y,size,0,2*pi)
    ctx.fill()
  }
  links.forEach(([a,b],index)=>{
    const [x,y]=points[a], [u,v]=points[b]
    const mx=(x+u)/2+(v-y)*.24, my=(y+v)/2-(u-x)*.24
    ctx.strokeStyle=index%3===0?'#ffc483dc':'#9deaeeee'
    ctx.lineWidth=index%3?1.6:2.4
    ctx.beginPath()
    ctx.moveTo(x,y)
    ctx.quadraticCurveTo(mx,my,u,v)
    ctx.stroke()
    dot((x+2*mx+u)/4,(y+2*my+v)/4,3.2,'#fff6d9')
  })
  points.forEach(([x,y],i)=>{
    const size=i<5?8:5
    const color=i<6?'#ffad51':'#8ae7f7'
    ctx.shadowBlur=22
    ctx.shadowColor=color
    dot(x,y,size+3,color)
    ctx.shadowBlur=0
    dot(x,y,size-1,'#fffbe7')
    ctx.strokeStyle=color+'aa'
    ctx.lineWidth=2
    ctx.beginPath()
    ctx.arc(x,y,2.6*size,0,2*pi)
    ctx.stroke()
  })
}
