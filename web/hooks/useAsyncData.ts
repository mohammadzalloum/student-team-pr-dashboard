import { useEffect, useState } from "react";

export function useAsyncData<T>(load: () => Promise<T>, dependencies: unknown[]) {
  const [state, setState] = useState<{
    data: T | null;
    error: string | null;
    loading: boolean;
  }>({ data: null, error: null, loading: true });

  useEffect(() => {
    let active = true;

    queueMicrotask(() => {
      if (active) {
        setState((current) => ({ ...current, error: null, loading: true }));
      }
    });

    load()
      .then((value) => {
        if (!active) return;
        setState({ data: value, error: null, loading: false });
      })
      .catch((err: unknown) => {
        if (!active) return;
        setState({
          data: null,
          error: err instanceof Error ? err.message : "Something went wrong.",
          loading: false
        });
      });

    return () => {
      active = false;
    };
    // The caller controls the dependency list.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, dependencies);

  return state;
}
