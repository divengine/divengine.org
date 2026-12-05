<form class="{_entity}">[$fields] field =>
  <label>{^field.name}
    <input name="{$field.name}" type="{?( "{$field.type}" == "string" )?}text@else@number{/?}">
  </label>[/$fields]
</form>
