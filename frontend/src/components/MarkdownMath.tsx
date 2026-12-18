import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import 'katex/dist/katex.min.css';

interface MarkdownMathProps {
  content: string;
  className?: string;
}

export function MarkdownMath({ content, className = '' }: MarkdownMathProps) {
  return (
    <div className={`max-w-[65ch] text-[15px] leading-[1.65] text-slate-700 ${className}`}>
      <ReactMarkdown
        remarkPlugins={[remarkGfm, remarkMath]}
        rehypePlugins={[rehypeKatex]}
        components={{
          h1: ({ children }) => (
            <h1 className="text-[22px] font-bold tracking-[-0.02em] text-slate-950 mt-5 mb-2.5">
              {children}
            </h1>
          ),
          h2: ({ children }) => (
            <h2 className="text-[18px] font-bold tracking-[-0.015em] text-slate-950 mt-5 mb-2">
              {children}
            </h2>
          ),
          h3: ({ children }) => (
            <h3 className="text-[16px] font-semibold text-slate-900 mt-4 mb-1.5">
              {children}
            </h3>
          ),
          p: ({ children }) => (
            <p className="text-[15px] text-slate-700 my-2.5 leading-[1.65]">{children}</p>
          ),
          ul: ({ children }) => (
            <ul className="list-disc pl-5 space-y-1.5 text-[15px] text-slate-700 my-2.5">
              {children}
            </ul>
          ),
          ol: ({ children }) => (
            <ol className="list-decimal pl-5 space-y-1.5 text-[15px] text-slate-700 my-2.5">
              {children}
            </ol>
          ),
          li: ({ children }) => <li className="text-[15px] text-slate-700">{children}</li>,
          strong: ({ children }) => <strong className="font-semibold text-slate-950">{children}</strong>,
          blockquote: ({ children }) => (
            <blockquote className="border-l-2 border-[#1D4ED8] bg-blue-50/70 px-4 py-2.5 my-3.5 rounded-r-lg text-slate-800 text-[14px]">
              {children}
            </blockquote>
          ),
          code: ({ className: codeClass, children }) => {
            const isBlock = Boolean(codeClass && codeClass.includes('language-'));
            if (isBlock) {
              return (
                <pre className="bg-[#0E1117] border border-slate-800 rounded-lg p-3.5 overflow-x-auto my-3.5 text-[13px] font-mono text-slate-100">
                  <code>{children}</code>
                </pre>
              );
            }
            return (
              <code className="bg-slate-100 border border-slate-200 text-[#1E40AF] px-1.5 py-0.5 rounded text-[13px] font-mono">
                {children}
              </code>
            );
          },
          table: ({ children }) => (
            <div className="overflow-x-auto my-4 border border-slate-200 rounded-lg">
              <table className="w-full text-[13px] text-left">{children}</table>
            </div>
          ),
          th: ({ children }) => (
            <th className="bg-slate-50 px-3 py-2 font-semibold text-slate-900 border-b border-slate-200">
              {children}
            </th>
          ),
          td: ({ children }) => (
            <td className="px-3 py-2 text-slate-700 border-b border-slate-100">{children}</td>
          ),
        }}
      >
        {content}
      </ReactMarkdown>
    </div>
  );
}
