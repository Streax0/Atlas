type BannerProps = {
  tone: "error" | "offline" | "success" | "info";
  children: string;
};

export function Banner({ tone, children }: BannerProps) {
  return (
    <p
      className={`banner banner-${tone}`}
      role={tone === "error" || tone === "offline" ? "alert" : "status"}
    >
      {children}
    </p>
  );
}
