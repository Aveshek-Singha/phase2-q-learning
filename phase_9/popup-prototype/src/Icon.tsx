const paths = {
  "copy": "M9 9h11v12H9z M15 6V3H4v12h2",
  "bookmark": "M6 3h12v18l-6-4-6 4z",
  "history": "M3 11a9 9 0 1 1 2 7M3 5v6h6M12 7v5l3 2",
  "settings": "M3 7h4m4 0h10M3 17h10m4 0h4 M11 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0M17 17a2 2 0 1 1-4 0 2 2 0 1 1 4 0",
  "globe": "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0 M2 12h20M12 2q-9 10 0 20 9-10 0-20",
  "left": "M15 5l-7 7 7 7",
  "right": "M9 5l7 7-7 7",
  "down": "M5 9l7 7 7-7",
  "close": "M6 6l12 12M6 18L18 6",
  "help": "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0 M9 9a3 3 0 1 1 4 3q-1 0-1 2M12 17v.3"
};
export function Icon({name}: {name: keyof typeof paths}) {
  return <svg aria-hidden="true" viewBox="0 0 24 24"><path d={paths[name]}/></svg>;
}
