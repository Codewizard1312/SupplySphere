// Reusable Power Query M function template for portable Gold CSV ingestion
// Parameter `DataRoot` is configured in SupplySphere.SemanticModel/definition/expressions.tmdl
(TableName as text) as table =>
let
    Source = Csv.Document(
        File.Contents(DataRoot & "\" & TableName & ".csv"),
        [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]
    ),
    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true])
in
    Promoted
