import { ReactNode } from "react";

import { useRepoConfig } from "../hooks/useRepoConfig";
import { EmptyState, LoadingState } from "./StateViews";

type Props = {
  children: (config: NonNullable<ReturnType<typeof useRepoConfig>["config"]>) => ReactNode;
};

export function PageGuard({ children }: Props) {
  const { config, loaded } = useRepoConfig();
  if (!loaded) return <LoadingState />;
  if (!config) return <EmptyState title="Repository is not configured." actionHref="/" />;
  return <>{children(config)}</>;
}
