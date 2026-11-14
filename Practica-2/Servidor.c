#include <errno.h>
#include <fcntl.h>
#include <netinet/in.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/socket.h>
#include <sys/types.h>
#include <unistd.h>

int preparar_escucha(void)
{
    struct sockaddr_in direccion = {0};
    int escucha = socket(AF_INET, SOCK_STREAM, 0);

    if (escucha == -1) {
        perror("socket");
        return -1;
    }

    direccion.sin_family = AF_INET;
    direccion.sin_addr.s_addr = htonl(INADDR_ANY);
    direccion.sin_port = htons(9999);

    if (bind(escucha, (struct sockaddr *)&direccion, sizeof(direccion)) == -1) {
        perror("bind");
        if (close(escucha) == -1)
            perror("close escucha");
        return -1;
    }

    if (listen(escucha, 10) == -1) {
        perror("listen");
        if (close(escucha) == -1)
            perror("close escucha");
        return -1;
    }

    return escucha;
}

int enviar_fichero(int conexion)
{
    char buffer[4096];
    ssize_t leidos;
    int estado = EXIT_SUCCESS;
    int fichero = open("Google.html", O_RDONLY);

    if (fichero == -1) {
        perror("open Google.html");
        return EXIT_FAILURE;
    }

    for (;;) {
        leidos = read(fichero, buffer, sizeof(buffer));
        if (leidos == 0)
            break;
        if (leidos == -1) {
            if (errno == EINTR)
                continue;
            perror("read Google.html");
            estado = EXIT_FAILURE;
            break;
        }

        ssize_t enviados = 0;
        while (enviados < leidos) {
            ssize_t escritos = write(conexion, buffer + enviados, leidos - enviados);

            if (escritos == -1 && errno == EINTR)
                continue;
            if (escritos <= 0) {
                if (escritos == -1)
                    perror("write conexion");
                else
                    fprintf(stderr, "write conexion: no se han enviado bytes\n");
                estado = EXIT_FAILURE;
                break;
            }
            enviados += escritos;
        }
        if (estado == EXIT_FAILURE)
            break;
    }

    if (close(fichero) == -1) {
        perror("close Google.html");
        estado = EXIT_FAILURE;
    }
    return estado;
}

void atender_conexion(int escucha, int conexion)
{
    int estado = EXIT_FAILURE;

    /* The child does not accept connections; only the parent keeps listening. */
    if (close(escucha) == -1)
        perror("close escucha del hijo");
    else
        estado = enviar_fichero(conexion);

    /* Closing the connection marks the end of the file for the client. */
    if (close(conexion) == -1) {
        perror("close conexion del hijo");
        estado = EXIT_FAILURE;
    }
    exit(estado);
}

int aceptar_conexiones(int escucha)
{
    for (;;) {
        int conexion = accept(escucha, NULL, NULL);
        if (conexion == -1) {
            if (errno == EINTR)
                continue;
            perror("accept");
            return EXIT_FAILURE;
        }

        pid_t hijo = fork();
        if (hijo == 0)
            atender_conexion(escucha, conexion);
        if (hijo == -1)
            perror("fork");

        /* The parent releases its copy without waiting for the transfer. */
        if (close(conexion) == -1)
            perror("close conexion del padre");
    }
}

int main(void)
{
    struct sigaction accion = {0};
    int escucha;
    int estado;

    accion.sa_handler = SIG_IGN;
    if (sigemptyset(&accion.sa_mask) == -1) {
        perror("sigemptyset");
        return EXIT_FAILURE;
    }
    /* Linux reaps terminated children when SIGCHLD is explicitly ignored. */
    if (sigaction(SIGCHLD, &accion, NULL) == -1) {
        perror("sigaction SIGCHLD");
        return EXIT_FAILURE;
    }
    /* A disconnected client must cause a write error, not terminate the child. */
    if (sigaction(SIGPIPE, &accion, NULL) == -1) {
        perror("sigaction SIGPIPE");
        return EXIT_FAILURE;
    }

    escucha = preparar_escucha();
    if (escucha == -1)
        return EXIT_FAILURE;

    estado = aceptar_conexiones(escucha);
    if (close(escucha) == -1) {
        perror("close escucha");
        estado = EXIT_FAILURE;
    }
    return estado;
}
