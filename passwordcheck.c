#include <cs50.h>
#include <stdio.h>

int main(void)
{
    string password = get_string("Enter your desired password to check: ");

    int length = 0;
    while (password[length] != '\0')
    {
        length++;
    }
    printf("Password length: %i\n", length);

    if (length < 6)
    {
        printf("Strength: Weak (Too short!)\n");
    }
    else if (length >= 6 && length < 10)
    {
        printf("Strength: Moderate\n");
    }
    else
    {
        printf("Strength: Strong\n");
    }
}
