export interface {$entity} {[$fields] field =>
    {$field.name}: {?( "{$field.type}" == "string" )?}string@else@number{/?};[/$fields]
}
