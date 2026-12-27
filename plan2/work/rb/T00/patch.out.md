<!-- patch: .github/workflows/ci.yml -->
```diff
--- a/.github/workflows/ci.yml
+++ b/.github/workflows/ci.yml
@@ -32,6 +32,7 @@
       referee: ${{ steps.filter.outputs.referee }}
       tracewright: ${{ steps.filter.outputs.tracewright }}
       specwright: ${{ steps.filter.outputs.specwright }}
+      analyst_iv_diagnose: ${{ steps.filter.outputs.analyst_iv_diagnose }}
     steps:
       - uses: actions/checkout@v4
         with:
@@ -42,26 +43,29 @@
           BASE_SHA: ${{ github.event.pull_request.base.sha }}
           HEAD_SHA: ${{ github.event.pull_request.head.sha }}
         run: |
-          lab=false; referee=false; tracewright=false; specwright=false
+          lab=false; referee=false; tracewright=false; specwright=false; analyst_iv_diagnose=false
           if [ "$EVENT_NAME" != "pull_request" ]; then
-            lab=true; referee=true; tracewright=true; specwright=true
+            lab=true; referee=true; tracewright=true; specwright=true; analyst_iv_diagnose=true
           else
             files=$(git diff --name-only "$BASE_SHA...$HEAD_SHA")
             echo "$files"
             if echo "$files" | grep -q '^\.github/'; then
-              lab=true; referee=true; tracewright=true; specwright=true
+              lab=true; referee=true; tracewright=true; specwright=true; analyst_iv_diagnose=true
             fi
             if echo "$files" | grep -q '^analytics-lab/'; then lab=true; fi
             if echo "$files" | grep -q '^referee/'; then referee=true; fi
             if echo "$files" | grep -q '^tracewright/'; then tracewright=true; fi
             # Specwright builds on Referee and Tracewright, so a change to either runs its tests too
             if echo "$files" | grep -q '^\(specwright\|referee\|tracewright\)/'; then specwright=true; fi
+            # Analyst's IV Diagnose imports Analyst's IV and not Referee, so a change to Analyst's IV runs its tests too
+            if echo "$files" | grep -q '^\(analyst-iv-diagnose\|analyst-iv\)/'; then analyst_iv_diagnose=true; fi
           fi
           {
             echo "lab=$lab"
             echo "referee=$referee"
             echo "tracewright=$tracewright"
             echo "specwright=$specwright"
+            echo "analyst_iv_diagnose=$analyst_iv_diagnose"
           } >> "$GITHUB_OUTPUT"
 
   shared-quality-gate:
@@ -199,3 +203,22 @@
         run: ruff check src tests
       - name: Test
         run: python -m pytest -q
+
+  analyst-iv-diagnose-quality-gate:
+    needs: changes
+    if: needs.changes.outputs.analyst_iv_diagnose == 'true'
+    runs-on: ubuntu-latest
+    defaults:
+      run:
+        working-directory: analyst-iv-diagnose
+    steps:
+      - uses: actions/checkout@v4
+      - uses: actions/setup-python@v5
+        with:
+          python-version: "3.12"
+      - name: Install projects
+        run: python -m pip install uv && uv pip install --system -e "../analyst-iv[llm]" -e '.[dev]'
+      - name: Lint
+        run: ruff check src tests
+      - name: Test
+        run: python -m pytest -q
```
