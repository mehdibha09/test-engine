#!/usr/bin/env node
// Builds the 2560x1440 YouTube banner -> brand/banner.jpg
import { writeFileSync } from 'node:fs';
import { createCanvas, GlobalFonts, loadImage } from '@napi-rs/canvas';

GlobalFonts.registerFromPath('node_modules/@fontsource/anton/files/anton-latin-400-normal.woff2', 'Anton');
GlobalFonts.registerFromPath('node_modules/@fontsource/inter/files/inter-latin-900-normal.woff2', 'Inter');

const c = createCanvas(2560, 1440);
const x = c.getContext('2d');
x.fillStyle = '#071433';
x.fillRect(0, 0, 2560, 1440);
x.translate(1280, 720);
x.fillStyle = 'rgba(255,140,40,0.10)';
for (let i = 0; i < 20; i++) {
  x.rotate(Math.PI / 10);
  x.beginPath();
  x.moveTo(0, 0);
  x.lineTo(1800, -130);
  x.lineTo(1800, 130);
  x.fill();
}
x.setTransform(1, 0, 0, 1, 0, 0);
// everything important stays inside the 1546x423 "safe area"
const avatar = await loadImage('brand/avatar.png');
x.save();
x.beginPath();
x.arc(710, 720, 185, 0, Math.PI * 2);
x.clip();
x.drawImage(avatar, 525, 535, 370, 370);
x.restore();
x.textBaseline = 'alphabetic';
x.font = '210px Anton';
x.fillStyle = '#fff1d6';
x.fillText('RELENTLESS', 940, 735);
const w = x.measureText('RELENTLESS ').width;
x.fillStyle = '#ff5436';
x.fillText('INK', 940 + w, 735);
x.font = '900 52px Inter';
x.fillStyle = '#ffd23f';
x.fillText('TRUE STORIES OF PEOPLE WHO WOULD NOT QUIT', 946, 840);
writeFileSync('brand/banner.jpg', c.toBuffer('image/jpeg', 90));
console.log('brand/banner.jpg');
