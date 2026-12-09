
import sqlglot
from sqlglot import exp

def validate_sql(sql):
    try:
        statements = sqlglot.parse(sql, read="sqlite")

        # Allow exactly one SQL statement
        if len(statements) != 1 or statements[0] is None:
            raise ValueError("Only one SQL statement is allowed.")

        tree = statements[0]

        # Allow SELECT queries only
        if not isinstance(tree, exp.Select):
            raise ValueError("Only SELECT queries are allowed.")

        # Block potentially destructive operations
        forbidden = (
            exp.Insert,
            exp.Update,
            exp.Delete,
            exp.Create,
            exp.Drop,
            exp.Alter,
            exp.Command,
            exp.Pragma,
        )

        for node in tree.walk():
            if isinstance(node, forbidden):
                raise ValueError("Unsafe SQL operation detected.")

        return True

    except sqlglot.errors.ParseError:
        raise ValueError("Invalid SQL syntax.")
