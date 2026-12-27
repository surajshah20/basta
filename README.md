# Basta — the night before school

**Live Demo:** https://basta-pi.vercel.app/

Pack a school bag tonight and hang it by your door at seven.

An interactive evening-to-morning concept by [Rash Studio](https://rashstudio.in): name a school bag, sharpen and gold-stamp a pencil, fill the tin, cover the exercise books in brown paper, check everything laid out on the table, pack the bag, and ring the morning bell.

## Tech Stack

- [Vite](https://vite.dev/)
- Vanilla JavaScript & CSS
- [GSAP](https://gsap.com/) animations
- Local WebP imagery & bundled fonts (`public/`)

## Local Development

```bash
npm install
npm run dev
```

## Build

```bash
npm run build
npm run preview
```

## Hosting

This is a static frontend site (`dist/` output, no backend or environment variables required).

For Vercel:
- **Framework Preset:** Vite
- **Build Command:** `npm run build`
- **Output Directory:** `dist`
