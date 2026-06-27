# NovaLang Language Specification v1.0

## Overview

NovaLang is a dynamically-typed, interpreted scripting language with clean syntax inspired by modern languages like Rust, Swift, and JavaScript. It is designed to be easy to learn while demonstrating real compiler engineering principles.

---

## Data Types

| Type    | Example              | Description                    |
|---------|----------------------|--------------------------------|
| integer | `42`, `-7`           | 64-bit signed integer          |
| float   | `3.14`, `-0.5`       | 64-bit floating point          |
| string  | `"hello"`, `'world'` | UTF-8 text (single or double)  |
| boolean | `true`, `false`      | Boolean truth value            |
| null    | `null`               | Absence of value               |

---

## Variables

Variables are declared with `let`. Re-assignment uses bare `=`.

```nova
let x = 10;
let name = "Usman";
let pi = 3.14159;

x = 20;        // re-assign
name = "Ali";
```

---

## Arithmetic Operators

| Operator | Description    | Example        |
|----------|----------------|----------------|
| `+`      | Add / concat   | `1 + 2` → `3` |
| `-`      | Subtract       | `5 - 3` → `2` |
| `*`      | Multiply       | `4 * 5` → `20`|
| `/`      | Divide         | `7 / 2` → `3.5`|
| `%`      | Modulo         | `10 % 3` → `1`|

String concatenation uses `+`:

```nova
let greeting = "Hello, " + "Usman";
let msg = "Count: " + 42;  // auto-converts number
```

---

## Comparison Operators

| Operator | Meaning               |
|----------|-----------------------|
| `==`     | Equal                 |
| `!=`     | Not equal             |
| `<`      | Less than             |
| `>`      | Greater than          |
| `<=`     | Less than or equal    |
| `>=`     | Greater than or equal |

---

## Logical Operators

```nova
true and false  // false
true or false   // true
not true        // false
```

Short-circuit evaluation: `and` stops on the first `false`, `or` stops on the first `true`.

---

## Control Flow

### If / Else

```nova
if age >= 18 {
    print("Adult");
} else {
    print("Minor");
}
```

Else-if chaining:

```nova
if score >= 90 {
    print("A");
} else {
    if score >= 80 {
        print("B");
    } else {
        print("C");
    }
}
```

### While Loop

```nova
let i = 0;
while i < 10 {
    print(i);
    i = i + 1;
}
```

---

## Functions

Functions are declared with `fn` and may take parameters and return values.

```nova
fn greet(name) {
    print("Hello, " + name + "!");
}

fn add(a, b) {
    return a + b;
}

greet("Usman");
let result = add(3, 4);  // 7
```

### Recursion

```nova
fn factorial(n) {
    if n <= 1 {
        return 1;
    }
    return n * factorial(n - 1);
}

print(factorial(6));  // 720
```

### Closures

Functions capture variables from their enclosing scope:

```nova
let base = 100;

fn add_base(n) {
    return n + base;  // 'base' from outer scope
}

print(add_base(5));  // 105
```

---

## Built-in Functions

| Function       | Description                             |
|----------------|-----------------------------------------|
| `print(v)`     | Print value to stdout                   |
| `input(prompt)`| Read a line from stdin                  |
| `len(s)`       | Length of string or list                |
| `type(v)`      | Type name as string                     |
| `int(v)`       | Convert to integer                      |
| `float(v)`     | Convert to float                        |
| `str(v)`       | Convert to string                       |
| `bool(v)`      | Convert to boolean                      |

---

## Comments

```nova
// This is a single-line comment

let x = 42;  // inline comment
```

---

## String Escape Sequences

| Sequence | Meaning      |
|----------|--------------|
| `\n`     | Newline      |
| `\t`     | Tab          |
| `\r`     | Carriage return |
| `\\`     | Backslash    |
| `\"`     | Double quote |
| `\'`     | Single quote |

---

## Scoping Rules

NovaLang uses **lexical (static) scoping**:

- Each block `{ }` creates a new scope.
- Variables are looked up in the current scope, then outer scopes.
- `let` always declares in the current scope.
- Re-assignment (`name = value`) walks up the chain to find the existing binding.

```nova
let x = 1;

if true {
    let x = 2;  // new 'x', shadows outer
    print(x);   // 2
}

print(x);  // 1 — outer x unchanged
```
