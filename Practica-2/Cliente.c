#include <arpa/inet.h>
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/socket.h>
#include <unistd.h>

int conectar_servidor(const char *ip)
{
    struct sockaddr_in direccion = {0};
    int conexion;
    int resultado;

    direccion.sin_family = AF_INET;
    direccion.sin_port = htons(9999);
    resultado = inet_pton(AF_INET, ip, &direccion.sin_addr);
    if (resultado != 1) {
        if (resultado == -1)
            perror("inet_pton");
        else
            fprintf(stderr, "Direccion IPv4 no valida: %s\n", ip);
        return -1;
    }

    conexion = socket(AF_INET, SOCK_STREAM, 0);
    if (conexion == -1) {
        perror("socket");
        return -1;
    }

    if (connect(conexion, (struct sockaddr *)&direccion, sizeof(direccion)) == -1) {
        perror("connect");
        if (close(conexion) == -1)
            perror("close conexion");
        return -1;
    }
    return conexion;
}

int recibir_fichero(int conexion)
{
    char buffer[4096];

    for (;;) {
        ssize_t leidos = read(conexion, buffer, sizeof(buffer));
        if (leidos == 0)
            return EXIT_SUCCESS;
        if (leidos == -1) {
            if (errno == EINTR)
                continue;
            perror("read conexion");
            return EXIT_FAILURE;
        }

        ssize_t mostrados = 0;
        while (mostrados < leidos) {
            ssize_t escritos = write(STDOUT_FILENO, buffer + mostrados, leidos - mostrados);

            if (escritos == -1 && errno == EINTR)
                continue;
            if (escritos <= 0) {
                if (escritos == -1)
                    perror("write salida estandar");
                else
                    fprintf(stderr, "write salida estandar: no se han escrito bytes\n");
                return EXIT_FAILURE;
            }
            mostrados += escritos;
        }
    }
}

int main(int argc, char *argv[])
{
    int conexion;
    int estado;

    if (argc != 2) {
        fprintf(stderr, "Uso: %s IP_Servidor\n", argv[0]);
        return EXIT_FAILURE;
    }

    conexion = conectar_servidor(argv[1]);
    if (conexion == -1)
        return EXIT_FAILURE;

    estado = recibir_fichero(conexion);
    if (close(conexion) == -1) {
        perror("close conexion");
        estado = EXIT_FAILURE;
    }
    return estado;
}
