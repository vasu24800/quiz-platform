import type { CSSProperties, ReactNode } from "react";

export function Alert({
  variant = "error",
  children,
  role = "alert",
}: {
  variant?: "error" | "success";
  children: ReactNode;
  role?: "alert" | "status";
}) {
  return <div className={`alert alert-${variant}`} role={role}>{children}</div>;
}

export function Card({
  children,
  className = "",
  style,
}: {
  children: ReactNode;
  className?: string;
  style?: CSSProperties;
}) {
  return (
    <section className={`card ${className}`.trim()} style={style}>
      {children}
    </section>
  );
}

export function FieldError({ id, message }: { id: string; message?: string }) {
  if (!message) return null;
  return (
    <p className="field-error" id={id} role="alert">
      {message}
    </p>
  );
}
