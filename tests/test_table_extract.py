import unittest
from src.table_extract import table_rows

def xml(table, context=""):
    return f"""<article><front><article-meta><article-id pub-id-type="pmc">synthetic</article-id></article-meta></front><body><p>{context}</p><table-wrap><caption><p>Results (mean ± SD)</p></caption>{table}</table-wrap></body></article>""".encode()

class TableTests(unittest.TestCase):
    def test_explicit_stat_and_p(self):
        x=xml("""<table><thead><tr><th>Measure</th><th>Test statistic</th><th>p-value</th></tr></thead>
          <tbody><tr><td>A</td><td>t(28) = 0.20</td><td>.84</td></tr>
          <tr><td>B</td><td>z = 1.23</td><td>.03</td></tr></tbody></table>""")
        checks,_,log=table_rows(x)
        self.assertEqual([r["status"] for r in checks],["consistent_under_assumptions","candidate_inconsistency"])
        self.assertNotEqual(checks[0]["stat_anchor"],checks[0]["p_anchor"])
        self.assertEqual(len(log),1)
    def test_numeric_df_columns(self):
        x=xml("""<table><thead><tr><th>F</th><th>df1</th><th>df2</th><th>p</th></tr></thead>
        <tbody><tr><td>4.20</td><td>2</td><td>28</td><td>&lt;.05</td></tr></tbody></table>""")
        checks,_,_=table_rows(x)
        self.assertEqual(len(checks),1)
        self.assertEqual(checks[0]["status"],"consistent_under_assumptions")
        self.assertEqual(len(checks[0]["df_anchors"].split(";")),2)
    def test_no_inferred_df(self):
        x=xml("""<table><thead><tr><th>Group (n=20)</th><th>F</th><th>p</th></tr></thead>
        <tr><td>1.20 ± 0.40</td><td>4.2</td><td>.03</td></tr></table>""")
        checks,desc,_=table_rows(x)
        self.assertEqual(checks[0]["status"],"not_checkable")
        self.assertEqual(desc[0]["n"],"20")
        self.assertEqual(desc[0]["data_type"],"")
        self.assertEqual(desc[0]["scale_anchor"],"")
    def test_span_and_distinct_headers(self):
        x=xml("""<table><thead><tr><th rowspan="2">Measure</th><th colspan="2">ADHD (n=10)</th></tr>
        <tr><th>Mean</th><th>SD</th></tr></thead>
        <tbody><tr><td>Score</td><td>2.10</td><td>0.50</td></tr></tbody></table>""")
        _,d,l=table_rows(x)
        self.assertEqual(l[0]["status"],"extracted")
        self.assertEqual((d[0]["mean"],d[0]["sd"],d[0]["n"]),("2.10","0.50","10"))
        self.assertNotEqual(d[0]["source_anchor"],d[0]["sd_anchor"])
    def test_ragged(self):
        x=xml("""<table><thead><tr><th>F</th><th>p</th></tr></thead><tr><td>1</td></tr></table>""")
        c,d,l=table_rows(x)
        self.assertFalse(c or d);self.assertEqual(l[0]["status"],"not_extracted")
    def test_adjustment(self):
        x=xml("""<table><thead><tr><th>Test statistic</th><th>p</th></tr></thead><tr><td>z = 1.23</td><td>.03</td></tr></table>""","Bonferroni correction")
        c,_,_=table_rows(x)
        self.assertEqual(c[0]["status"],"not_checkable")
    def test_no_cross_row_repeated_stat(self):
        x=xml("""<table><thead><tr><th>Test statistic</th><th>p</th></tr></thead>
        <tr><td rowspan="2">z = 1.23</td><td>.03</td></tr><tr><td>.21</td></tr></table>""")
        c,_,_=table_rows(x);self.assertEqual(len(c),1)
    def test_conflicting_n_unknown(self):
        x=xml("""<table><thead><tr><th>Group (n=20)</th><th>n</th></tr></thead>
        <tr><td>1.20 ± 0.40</td><td>10</td></tr></table>""")
        _,d,_=table_rows(x);self.assertEqual(d[0]["n"],"")
if __name__=="__main__":unittest.main()
