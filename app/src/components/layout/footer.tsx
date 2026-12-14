"use client";

import { useState, useRef, useEffect } from "react";
import { useLocale, useTranslations } from "next-intl";
import { ChevronDown } from "lucide-react";
import { Link, linkVariants } from "@/components/ui/link";
import { VersionLink } from "@/components/layout/version-link";
import { FeedbackDialog } from "@/components/feedback/feedback-dialog";
import { useConfig } from "@/lib/config/config-context";

function FooterDropdown({ label, items }: {
  label: string;
  items: readonly (
    | { href: string; label: string; divider?: undefined; target?: string }
    | { divider: true; href?: undefined; label?: undefined }
  )[];
}) {
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener("click", handler);
    return () => document.removeEventListener("click", handler);
  }, []);

  return (
    <div ref={ref} className="relative inline-flex items-center">
      <button
        onClick={() => setOpen((v) => !v)}
        className={`inline-flex items-center gap-1 bg-transparent border-none cursor-pointer text-xs transition-colors hover:text-text-muted ${open ? "text-text-muted" : "text-inherit"}`}
      >
        {label}
        <ChevronDown className={`size-2.5 transition-transform ${open ? "rotate-180" : ""}`} />
      </button>
      {open && (
        <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 min-w-[180px] rounded-lg border border-border bg-surface-raised py-1.5 shadow-lg z-50 after:absolute after:-bottom-[5px] after:left-1/2 after:-translate-x-1/2 after:rotate-45 after:size-2 after:bg-surface-raised after:border-r after:border-b after:border-border">
          {items.map((item, i) =>
            item.divider ? (
              <hr key={i} className="my-1 border-t border-border" />
            ) : (
              <Link
                key={item.href}
                href={item.href}
                target={item.target}
                onClick={() => setOpen(false)}
                variant="subtle"
                className="block rounded-md px-3 py-1.5 text-[13px] hover:bg-surface-raised hover:text-text-primary"
              >
                {item.label}
              </Link>
            )
          )}
        </div>
      )}
    </div>
  );
}

const Sep = () => <span className="px-2 text-xs text-text-dim select-none">·</span>;

// FAO publishes this notice in English, Spanish and French only.
const faoPrivacyNoticeUrl = (locale: string) =>
  `https://www.fao.org/contact-us/data-protection-and-privacy/${["es", "fr"].includes(locale) ? locale : "en"}/`;

export function Footer() {
  const t = useTranslations("Footer");
  const locale = useLocale();
  const { config } = useConfig();
  const [feedbackOpen, setFeedbackOpen] = useState(false);

  // Email links use ?feedback; drop it once read so a refresh doesn't reopen the dialog.
  useEffect(() => {
    const url = new URL(window.location.href);
    if (!url.searchParams.has("feedback")) return;
    url.searchParams.delete("feedback");
    window.history.replaceState(null, "", url);
    setFeedbackOpen(true);
  }, []);

  const docsLinks = [
    { href: `${config?.api.url ?? "/api"}/docs`, label: t("api"), target: "_blank" },
    { href: "https://github.com/forestdatapartnership/whisp/blob/main/layers_description.md", label: t("layerDescriptions"), target: "_blank" },
  ];
  const legalLinks = [
    { href: faoPrivacyNoticeUrl(locale), label: t("privacyPolicy"), target: "_blank" },
    { href: "/legal/terms-of-service", label: t("termsOfUse") },
    { href: "/legal/gee-data-separation", label: t("geeDataSeparation") },
  ];
  return (
    <footer className="flex flex-wrap items-center gap-y-1 border-t border-border px-8 py-4 text-xs text-text-dim">
      <span className="whitespace-nowrap pr-1">
        © 2026{" "}
        <Link href="https://openforis.org" variant="muted" target="_blank" rel="noopener noreferrer">
          Open Foris
        </Link>
      </span>
      <Sep />
      <Link
        href="https://openforis.org/whisp"
        variant="muted"
        className="whitespace-nowrap"
        target="_blank"
        rel="noopener noreferrer"
      >
        {t("about")}
      </Link>
      <Sep />
      <Link href="/faq" variant="muted" className="whitespace-nowrap">
        {t("faq")}
      </Link>
      <Sep />
      <Link href="/legal/license" variant="muted" className="whitespace-nowrap">
        {t("license")}
      </Link>
      <Sep />
      <FooterDropdown label={t("docs")} items={docsLinks} />
      <Sep />
      <FooterDropdown label={t("legal")} items={legalLinks} />
      <Sep />
      <button
        type="button"
        onClick={() => setFeedbackOpen(true)}
        className={`cursor-pointer whitespace-nowrap transition-colors ${linkVariants.muted}`}
      >
        {t("feedback")}
      </button>
      <FeedbackDialog open={feedbackOpen} onClose={() => setFeedbackOpen(false)} />
      <div className="ml-auto flex items-center">
        <VersionLink />
      </div>
    </footer>
  );
}
