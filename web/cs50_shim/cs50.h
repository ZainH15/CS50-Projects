// Minimal header-only stand-in for the CS50 library so the course source files
// in this repository can be compiled outside of the CS50 IDE (e.g. in Docker).
// Only the pieces used by this repo (`string`, `get_string`) are provided.
#ifndef CS50_SHIM_H
#define CS50_SHIM_H

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

typedef char *string;

static inline string get_string(const char *prompt, ...)
{
    if (prompt != NULL)
    {
        fputs(prompt, stdout);
        fflush(stdout);
    }

    size_t capacity = 0;
    char *line = NULL;
    ssize_t read = getline(&line, &capacity, stdin);
    if (read < 0)
    {
        free(line);
        return NULL;
    }
    while (read > 0 && (line[read - 1] == '\n' || line[read - 1] == '\r'))
    {
        line[--read] = '\0';
    }
    return line;
}

static inline int get_int(const char *prompt, ...)
{
    string s = get_string(prompt);
    int value = s ? atoi(s) : 0;
    free(s);
    return value;
}

#endif
