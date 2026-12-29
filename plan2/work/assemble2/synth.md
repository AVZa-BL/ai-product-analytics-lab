# Front matter: markers here are ignored

<!-- file: ignored/front.txt -->
```text
front matter is never extracted
```

## Task T01 — first

<!-- file: pkg/a.txt -->
```text
alpha
beta
```

<!-- file: pkg/empty.txt -->
```
```

<!-- file: pkg/readme.md -->
````markdown
# Quoted README

<!-- file: pkg/not-a-block.txt -->
```text
inside a longer fence: not a marker
```
````

```text
a plain block with no marker is skipped
```

## Task T02 — second

<!-- copy: pkg/b.txt from pkg/a.txt -->
```diff
--- a/pkg/b.txt
+++ b/pkg/b.txt
@@ -1,2 +1,2 @@
-alpha
+ALPHA
 beta
```

<!-- copy: pkg/c.txt from pkg/a.txt -->
```diff
```

<!-- patch: pkg/a.txt -->
```diff
--- a/pkg/a.txt
+++ b/pkg/a.txt
@@ -1,2 +1,3 @@
 alpha
 beta
+gamma
```

<!-- file: pkg/a.txt -->
```text
replaced
```

## Manual task T03 — by hand

<!-- file: pkg/manual.txt -->
```text
a manual task may hold a block too
```

## Other heading

<!-- file: pkg/after.txt -->
```text
not in any task
```
