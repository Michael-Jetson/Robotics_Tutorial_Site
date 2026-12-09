// 用 KaTeX 在编译时排公式，并把 LaTeX 源码留在外层元素的 data-tex 上，
// 这样读者复制公式时能拿到源码（见 src/components/MarkdownContent.astro 的复制处理）。
// 写法照 rehype-katex 7：remark-math 产出的 code.language-math（块公式外面包一层 pre）。
import katex from 'katex';
import { fromHtmlIsomorphic } from 'hast-util-from-html-isomorphic';
import { toText } from 'hast-util-to-text';
import { visitParents, SKIP } from 'unist-util-visit-parents';

export default function rehypeKatexTex(options = {}) {
	return (tree) => {
		visitParents(tree, 'element', (element, parents) => {
			const classes = Array.isArray(element.properties.className) ? element.properties.className : [];
			const languageMath = classes.includes('language-math');
			const mathDisplay = classes.includes('math-display');
			const mathInline = classes.includes('math-inline');
			if (!languageMath && !mathDisplay && !mathInline) return;

			let displayMode = mathDisplay;
			let scope = element;
			let parent = parents[parents.length - 1];
			if (element.tagName === 'code' && languageMath && parent?.type === 'element' && parent.tagName === 'pre') {
				scope = parent;
				parent = parents[parents.length - 2];
				displayMode = true;
			}
			if (!parent) return;

			const tex = toText(scope, { whitespace: 'pre' });
			const html = katex.renderToString(tex, { ...options, displayMode, throwOnError: false });
			const wrapper = {
				type: 'element',
				tagName: displayMode ? 'div' : 'span',
				properties: { className: ['rt-math'], dataTex: tex, ...(displayMode ? { dataDisplay: '' } : {}) },
				children: fromHtmlIsomorphic(html, { fragment: true }).children,
			};
			parent.children.splice(parent.children.indexOf(scope), 1, wrapper);
			return SKIP;
		});
	};
}
