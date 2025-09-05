#include <arpa/inet.h>
#include <ctype.h>
#include <netdb.h>
#include <netinet/in.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <sys/socket.h>
#include <sys/types.h>
#include <unistd.h>
#define MAXLINE 8192


int main(int argc, char **argv) {

int clientfd;
int port;
char *host;
char buf[MAXLINE];

host = argv[3];
port = atoi(argv[2]);

struct hostent *hp;
struct sockaddr_in serveraddr;
 if ((clientfd = socket(AF_INET, SOCK_STREAM, 0)) < 0) return -1;
 if ((hp = gethostbyname(host)) == NULL) return -2;
bzero((char *)&serveraddr, sizeof(serveraddr));
serveraddr.sin_family = AF_INET;
bcopy((char *)hp->h_addr_list[0], (char *)&serveraddr.sin_addr.s_addr,hp->h_length);
serveraddr.sin_port = htons(port);

printf("Client is trying to connect to %s (%s:%d).\n", host,
         inet_ntoa(serveraddr.sin_addr), port);
if (connect(clientfd, (struct sockaddr *)&serveraddr, sizeof(serveraddr)) < 0)
    return -1;
printf("Client connected.\n");

strcpy(buf, "cs230 HELLO ");
strcat(buf, argv[1]);
strcat(buf, "\n");

ssize_t ns = send(clientfd, buf, strlen(buf), 0);

while (1) {
ssize_t nr = recv(clientfd, buf, MAXLINE, 0);
char *x = strtok(buf, " ");

x = strtok(NULL, " ");

if(strcmp(x, "STATUS") != 0) {
printf("%s", x);
close(clientfd);
exit(0);
}

x = strtok(NULL, " ");

int number1 = atoi(x);

x = strtok(NULL, " ");

char *operate = x;

x = strtok(NULL, " ");
int number2 = atoi(x);

int answer;
if(strcmp(operate, "+") == 0) {
answer = number1 + number2;
}
if(strcmp(operate, "-") == 0) { 
answer = number1 - number2;
}
if(strcmp(operate, "*") == 0) { 
answer = number1 * number2;
}
if(strcmp(operate, "/") == 0) { 
answer = number1 / number2;
}

char temp[MAXLINE];
sprintf(temp, "%d\n", answer);
strcpy(buf, "cs230 ");
strcat(buf, temp);
ssize_t ns = send(clientfd, buf, strlen(buf), 0);
}


close(clientfd);
exit(0);

}

