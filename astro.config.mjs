// @ts-check
import { readFileSync } from 'node:fs';
import { defineConfig } from 'astro/config';
import starlight from '@astrojs/starlight';
import remarkMath from 'remark-math';
import rehypeKatexTex from './src/plugins/rehype-katex-tex.mjs';
import remarkCjkFriendly from 'remark-cjk-friendly';
import { VOLUMES } from './src/volumes.mjs';

// 左侧目录：由 scripts/build_content.py 按各卷文件生成
/** @type {{volume: string, overview: {label: string, slug: string}, parts: {label: string | null, pages: {label: string, slug: string}[]}[]}[]} */
const volumes = JSON.parse(readFileSync(new URL('./src/generated/volumes.json', import.meta.url), 'utf-8'));

// 卷号与卷名（全书唯一出处 src/volumes.mjs）
const VOLUME_LABEL = Object.fromEntries(VOLUMES.map((v) => [v.dir, `${v.no}　${v.name}`]));

// 每卷：卷导读 + 按“第 N 部”分组的各章（分组由 build_content.py 从卷导读的章节目录读出）
const sidebar = volumes.map(({ volume, overview, parts }) => ({
	label: VOLUME_LABEL[volume] ?? volume,
	collapsed: true,
	items: [
		{ label: overview.label, slug: overview.slug },
		...parts.flatMap((p) => (p.label ? [{ label: p.label, collapsed: true, items: p.pages }] : p.pages)),
	],
}));

// 阅读设置（版心宽度、字号、字体、证明展开、左侧目录收起）在页面绘制前套上，避免闪动；设置面板见 src/components/ReadingSettings.astro
const READER_BOOT = `(()=>{try{const s=JSON.parse(localStorage.getItem('rt-reader')||'{}');const d=document.documentElement.dataset;d.rtWidth=s.width||'standard';d.rtSize=s.size||'standard';d.rtFont=s.font||'serif';d.rtProof=s.proof||'closed';d.rtSidebar=s.sidebar||'shown';}catch(e){}})();`;

export default defineConfig({
	markdown: {
		remarkPlugins: [remarkMath, remarkCjkFriendly],
		rehypePlugins: [[rehypeKatexTex, { strict: 'ignore', output: 'html' }]],
	},
	integrations: [
		starlight({
			title: '机器人学笔记',
			description: '面向机器人学与具身智能的系统化多卷本教程',
			defaultLocale: 'root',
			locales: { root: { label: '简体中文', lang: 'zh-CN' } },
			social: [
				{ icon: 'github', label: 'GitHub', href: 'https://github.com/Michael-Jetson/Robotics_Tutorial' },
			],
			tableOfContents: { minHeadingLevel: 2, maxHeadingLevel: 3 },
			head: [{ tag: 'script', content: READER_BOOT }],
			components: {
				SiteTitle: './src/components/SiteTitle.astro',
				SocialIcons: './src/components/SocialIcons.astro',
				ThemeSelect: './src/components/ThemeSelect.astro',
				PageTitle: './src/components/PageTitle.astro',
				MarkdownContent: './src/components/MarkdownContent.astro',
				EditLink: './src/components/EditLink.astro',
			},
			customCss: [
				'@fontsource/noto-serif-sc/400.css',
				'@fontsource/noto-serif-sc/700.css',
				'@fontsource/noto-sans-sc/500.css',
				'@fontsource/noto-sans-sc/700.css',
				'katex/dist/katex.min.css',
				'./src/styles/theme.css',
			],
			sidebar,
		}),
	],
});
