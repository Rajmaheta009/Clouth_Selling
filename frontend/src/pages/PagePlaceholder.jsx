export default function PagePlaceholder({ eyebrow = "Coming next", title }) {
  return (
    <section className="mx-auto max-w-7xl px-5 py-20 lg:px-10 lg:py-32">
      <p className="mb-4 text-xs font-semibold uppercase tracking-[0.22em] text-[#c96e4b]">
        {eyebrow}
      </p>
      <h1 className="max-w-2xl font-serif text-6xl leading-[0.95] tracking-[-0.05em]">
        {title}
      </h1>
      <p className="mt-6 max-w-md text-sm leading-6 text-[#6d7d75]">
        This part of Friend's Brand is being shaped into the same considered
        experience as the rest of the edit.
      </p>
    </section>
  );
}
