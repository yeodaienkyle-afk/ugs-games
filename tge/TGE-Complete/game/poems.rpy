#This is a copy of poems.rpy from DDLC.
#Use this as a starting point if you would like to override with your own.

#Poems.rpy defines a poem class, a function for showing them, and all of the
#poems the game shows

#Define a class for Poem with the following fields:
#    author - The name of the author, each has a defined styles
#    title - The title of the poem
#    text - the poem's text as a blockquote
#    yuri_2 - This uses the creepy style for yuri's second act2 poem
#    yuri_3 - This uses Yuri's madness style for her third act2 poem
init python:
    class Poem:
        def __init__(self, author="", title="", text="", yuri_2=False, yuri_3=False):
            self.author = author
            self.title = title
            self.text = text
            self.yuri_2 = yuri_2
            self.yuri_3 = yuri_3

#Define all of the poems
    poem_y1 = Poem(
    author = "yuri",
    title = "Ghost Under the Light",
    text = """\
The tendrils of my hair illuminate beneath the amber glow.
Bathing.
It must be this one.
The last remaining streetlight to have withstood the test of time.
the last yet to be replaced by the sickening blue-green hue of the future.
I bathe. Calm; breathing air of the present but living in the past.
The light flickers.
I flicker back."""
    )

    poem_y2 = Poem(
    author = "yuri",
    title = "The Raccoon",
    text = """\
It happened in the dead of night while I was slicing bread for a guilty snack.
My attention was caught by the scuttering of a raccoon outside my window.
That was, I believe, the first time I noticed my strange tendencies as an unordinary human.
I gave the raccoon a piece of bread, my subconscious well aware of the consequences.
Well aware that a raccoon that is fed will always come back for more.
The enticing beauty of my cutting knife was the symptom.
The bread, my hungry curiosity.
The raccoon, an urge.

The moon increments its phase and reflects that much more light off of my cutting knife.
The very same light that glistens in the eyes of my raccoon friend.
I slice the bread, fresh and soft. The raccoon becomes excited.
Or perhaps I'm merely projecting my emotions onto the newly-satisfied animal.

The raccoon has taken to following me.
You could say that we've gotten quite used to each other.
The raccoon becomes hungry more and more frequently, so my bread is always handy.
Every time I brandish my cutting knife, the raccoon shows me its excitement.
A rush of blood. Classic Pavlovian conditioning. I slice the bread.
And I feed myself again."""
    )

    poem_y3 = Poem(
    author = "yurif2",
    title = "Heart of Fire",
    text = """\
A world of depth is doused in darkness
A lonely, dreadful place
Through murky smog we all must wander
In a confused, forgotten space

There are those whose hearts burn with light
Lighting flames to fight the storm
Granting sight to the bumbling blind
And the cold, making them warm

In the blackened fog expanse
I glimpse his fiery glow
Where there was fear and sorrow
Hope - will once more grow

I know not where my heart will stand
Beside a being of light
But with the touch of a caring hand
He'll set this dark world right"""
    )

    poem_n1 = Poem(
    author = "natsuki",
    title = "Eagles Can Fly",
    text = """\
Monkeys can climb
Crickets can leap
Horses can race
Owls can seek
Cheetahs can run
Eagles can fly
People can try
But that's about it."""
    )

    poem_n2 = Poem(
    author = "natsuki",
    title = "Amy Likes Spiders",
    text = """\
You know what I heard about Amy?
Amy likes spiders.
Icky, wriggly, hairy, ugly spiders!
That's why I'm not friends with her.

Amy has a cute singing voice.
I heard her singing my favorite love song.
Every time she sang the chorus, my heart would pound to the rhythm of the words.
But she likes spiders.
That's why I'm not friends with her.

One time, I hurt my leg really bad.
Amy helped me up and took me to the nurse.
I tried not to let her touch me.
She likes spiders, so her hands are probably gross.
That's why I'm not friends with her.

Amy has a lot of friends.
I always see her talking to people.
She probably talks about spiders.
What if her friends start to like spiders too?
That's why I'm not friends with her.

It doesn't matter if she has other hobbies.
It doesn't matter if she keeps it private.
It doesn't matter if it doesn't hurt anyone.

It's gross.
She's gross.
The world is better off without spider lovers.

And I'm gonna tell everyone.


Is anyone even reading this?"""
    )

    poem_n3 = Poem(
    author = "natsuki",
    title = "",
    text = """\
LS0tLS1CRUdJTiBQR1AgUFJJVkFURSBLRVkgQkxPQ0stLS0tLQoKeGNhR0JGdWtCelFCRUFEUkRx
MzB5QTZGZlFMRHdwN2ZkQktrbERlL0VRbHpwSkdKVXZBZytRTDFpVlpCT2MveAp1K1dCR0k4amdP
cGR2VElxcFRPOUoyeUhIN0JBMzhZY1UvS1ZRNHl2Y1ZKVkExY1hkcGt6djRFM2J3VWpjSTNTCm9j
UVN5Ylp2YWlPM3dsSzhROGxtSzBlKytYZkVPYUJUeDZjNldsOEJJenI1WlBsai9GbklqU1R0S2c1
am9kSGkKQjR4SktSVnBSaEJsK1llUFN0R0hZNndyQmcyamVOeXhPM21wRFNNR1gwcVRodjZ2MEx4
NWNiZTJaZ080OVZmLwpHcUtQeVZWZHUrbXE2cU9hUkh2ZHJLdDRuSXZSQWErcUlqWU00WDFQL3Aw
Qyt1amZMRW5nV1EvbzNXLzhUR0JhCmoyT1hhQXFwTENkREYvT0JZVW1DUGdvM1M1MnRSRHJKNXpi
ZnpQVmVnZEJLMXBBUzZ4cEtycG5qNFYrTHdzVmwKYm5PaTJLanBHS1pCUU4ycmFHYUZnZktlS2FV
cks3eTJwZnJ3OUVSQ0h0S0J1TVl6dUcxUlpKaFVPTVl1M3VFNgpjY3QvTkQxWUxtZXdYVFpMVUNJ
dWtwaGtJSWN1Z3VEUHdjSkVTOFMvODRINTF1Tmx5NUNUamIxVVdkQ0FkQnZoCkczUWJ0WFdCMk4x
bXV0Tmhrc2VaVzB4SUxXT09BT3VObzRZN3VBS2JiTzJTckM4VHFWQ1BNeDhtSHpOaGtjQUYKTVow
MmJTbzRrbkNJM3k3d2hINWJJZHZES2pVR2QvN3ZFUUFhQmhiS1hndzBQQzZMekpSUTU2bXZBNitp
TXNRNQozMlVhZXc5czRmU2hDcUpmVDFXRGZEUXhBZkgxZUQrV1A2aVBkUXlsaTA2WWpTK0dWVmRV
NDBxcGh3QVJBUUFCCi9na0RDUEtkQlFRNzN1K0dZUE03clVuVmhjZG5CRDFGVlo4RnU0ZUpidGJZ
RU4rU2tROUtRcHJPUHAzVHl5UW0KMTlIajRlTHNjc3d3M3gySVRaM0VvaTBRcVdBOUM3MWQzcE9u
R2NzbTVlcWNLZUNaMXEvbFd5UW5rUTlLZmZMbQpLNGdJeURXeDNSWnpwdW9sUzAzVjJ1QlVyWUlS
SWZLT3BRSFA4azdtNmsxVHc0Ykl3SGtKczJHTlJpMkFHUmdaCmZyNWhhM1lndXZrRmQyZ2MrKzRh
NDF3MnBDRHppVXo2cnRVUFFTWVgzYUVvOHhPRzBobGp2ZE1MelNGU3Z4dloKQit3L2o0M2hYNEh6
SDJFaVQ3UDcxY1RwV2MyVFRxTjcyaWNVdjRPTEV2WnF4N2QvN2c2TlI4RWdwZ2pqM3U5VgovdkhD
dGxnbWJBZHZLUnZwcWs3VGNtTWdJUkN0a0lHMVFWc3FBaGFRVEozNE02UTRYbjZEaTNqU1dZM3VQ
VHY5CjVNaHBNSllza2EvUmUvTkRrbXJQQUNlUzA2UlJtc01DVUFQYWRKWUJvTUVHd3VySmZDSEs0
dGlGek43OVhjakUKdVE5NThXTm5pMnpudWVuTUhKSE1xNVJXR3kwNk9RY0N6NDlMZ1JWa3FOVUti
SFd4WUQ1OWtFdzYvUm43bWF3YwpSMFRxUS9SSjR6eEh6RzlMU21RanhQemFRZCtDb1Y0eFdmK3FT
VTYvdjRGZlcxUTJNc2ZJS0p4b1dyQjFScG9zCjB2TDRJRlg4d3F1azR0RFpIU1l3azFESEQwMmxh
M3hWcnNmK3JLRWNKOVhMZFZ2dmw1RzZITXlXNTYwNGhUNDUKTjJITUFxZnR4UUppMW4xMkpUdTZR
MmZ3aDFDaU80YkVMczhsOW1hRXhsaXBnTjFRY01YK2h6NGlkaGNTYklKNgpDcVliR1pDdHRIdnlB
MFpQTkFhL2l3UmNDL1gyQUtTTzFQUWhTaXpQRnNMVWszcGJEYzFua2FPSlVyOXBVdDVYCk9CRW1h
QXFtNWx3SzU3WDlObXhMb080Z0NXK09pYkhxdUEwc0VFVGxuV3prUy9iWHVCcCt6Wml1NzB3YVRX
azUKb3BYTGIwNXpMWkJUTzZGbWdyWWdQSDVDL3JrbGZDVEdkS3d1czZ3VUZrWnUyR1JLZ2FsYy9O
Uk1kY0Nhd2RDOApHNlY4MEJnQnhybVVHeGhnTThTTkZ4U2gweTB5V1haOHJseEpNd2RDbnEvZjhm
ckQrWXdXMG1hU1NFbzBJQUgzCjhFTnJIQTE3aEVLV2NEMnlGRUllMWFIdmdsV3V6U2VabFBlNzI0
dlpkRE83U1M3Ull2QStZekFzZ2gyb21RVWoKbXpmRTZoamI3T1E2d01MVThCY3E2UjBSMkFuYWsv
QnY3ODB6VjFJVk9JQUVDRlc1b0RRZXo5OGZpWEJ6NE9QcwpUZVhtZTFJUUNvNTEzRmtBWE1McTlz
QVpKTUFYUnhyYWpjUGlRTlFNNFJSVERlQW0yZ25va2JQZ3RNSkpkcVc1CkRLeWlPSnpraXJsM3hG
aEZKeGRBdGJGQ2pPbnJFMGRZcVU5SjhCWDhTa283VDVTTk1aRHE4WWJuUjhhb3YzQ0gKc1dHWkQz
c3lWVmRFWFZFYUR4RlZFZVNFa3kzSVhGZzk3MXJEVGhNSW1yS1hIVERhSXd1SDc2eGJmQkh0VHVv
dwp5VjZjaDIvbEVnT0NQWGZ2ZXV5VjFldFQ1N1dPRXl2cS8xZkY4enpLY0Vhcml2eVZNNWtrZUxR
T2Y5c2hLRG1PCmtPUHRldEhJaXh6M1k1L3Erbkxyc2NBMkhCamloNm9GblArK05pSzFLZ1ZKcnVW
VVdZVytuZXdFSXdmK2xpcXgKZzFvZEpMNmVTbnhpWGRNR3k3RFlHbzV2a1liQTFMVC9jelVrV2Mr
R25wUW9UbGR0RDJVUnJ0dUpqN0J1V1FkUgpvMTQ5ZXJIY2ZHRlMva25uOHlwWlZxd0lBTlc2cEJP
Z25nMmpwYjRjV3NqOFdJTHdrRXlFQ1R2dkM4UU9QVTBxCk54enlPWG5aMHdFMm9CZFBJZWZ3dzNK
QlV1NUVORHhPWE5VZzZRcVpkOEpKVUp4RmRHSndZQ0x6WVNaZjhXdWcKay9TYUErMFZGQ3p3Q0dJ
SndiQVc4bUowalp5MDJvYlhIbjBwV2NCZDh4dS8yOGFzTnJhMFl2TnB5L2gwM3B6LwoxU0tmZkU4
ZDVxYkMwRGNmYk94aHlyWkV4REo0anhlWmdDeE4wY2xmTDhmcDEyamt0RWdYckcwK2t1cGVMdmw0
Cm9DeWJORml1WTY2bnRibU9qcUM2ZkR5aTBOK3JQL1dkZUZySnJ3TU1RaXdNU09sOUZ1d1lLT2pO
QkcxdmJtbkMKd1hBRUV3RUtBQm9GQWx1a0J6UUNHeThEQ3drSEF4VUtDQUllQVFJWGdBSVpBUUFL
Q1JEeURmM2pxVnpMWHhoegpELzlWUE8yd1RQMHBFSjk0dmVYMERHTnpYMmJaRS9DcEhBS2RXbjJV
UU9McEFnQ3dyTVRwR2ZwOGRpTi9MU1A4ClNKT25zSXMrSjY5TWovNkk5MHRMTjBWMkpEZTR5YVBC
bTdzcnJMdXdkdjBtMTAzaWZOWmtUSndvSHEvR0xUbnQKdmJkaG5CQXZFK3diUHRVSXRYSE1Qbmpa
WnRJZkRjU3ZyaGhJb1VlaHZnVEhWSnRrNHU5SXVHYlRobDUvdklhdApLeW5RQmdNSDIyaG9ZZGFn
MnZZMnhNS1AxYWp5ZDRLaE9rVFpFQzI2U3Q1eGhSRjI5VGcwbzloWGp6NlBBM0NzClV3cjRtZUVo
NFVRSEpGL2RnTnVPSnhhd004dHNrSFF3TnNYdStBMDRPcitkY3FhK2QrMFVxcDgwNmppbUYxY0MK
TGFwNWlsQXNuZ1cwVEhpRUk1ajhuMVgxMUZyT211ZVI0MEpBd3psYkxZK2IyUmg1L1FGOXgvVnVN
cjROWkZLcgp3UUU2RVJuVTdybUdTUjJPZGlrdkxaeTVONGdRZ0NmaHRFRFBROENTMzVPbC9MaWF5
Z2NCYU5JNFJmQmF2U2Q3ClNyWWVicThLMG5ncFZBcjJMc3ZjVEZ4Y0g3ZDJramIramtZZ0QwOC9Z
b20xb3U0a0JWc25vYlVSN0pRN2F6d2gKY2lGcFFaVytUb0VYL3JmUjdkZDJIdG01VVpNYi8za2lI
WTEyTWg0VEJsSFlnNnBZbmIrekRSMk0yZmxUbUtwQQpUc1BxMzg0ZnQ2Q2daK3F2eVdqRWl5UWd4
T3ZQYlJ4UDNwYzVqSVh1OFdwU2VCbVpYNWpnVmh0WW5nU0FtaklsCmxaVFBBQ1Buc1NYU010b3BB
eGlsaDNhWTZSNklvS1JrNjFhcjUxaTNzT0xzeWNmREJnUmJwQWMwQVFnQXhGY0MKRlE3SFFWa1dv
NzAwSFpVenNNUG16M3JrbkZrWHR4UDBWYm05WWRaSVhheGVvUC9CcmMyUVAxbHJ5Z0puWWwybwpF
NDJXaG8zcUwvakpTM0d4UXUyTS9HYlh0enZLZzI5RVJiR0ZSRnJXSXhUb1VHNzRxNU1MQ3llOElP
a3FUL2xjCkw3YU81ZjFhWWZ1WUpmNS9WSjZtYlRQT3I3ZXhhbThDYzVKZVQvZUdSam5oM2hzSG5E
d21zUTBDbGxIZ3VGVXcKMytCU0dWNDJ0aldqNUdCRXpBOCtzYUw2UG8xWG5FalUwemdxc3FtMlp2
S2FxMHErTmdBYkRSYVFnMnQ1RCtTUApNekVnQ1VZcnEvRW5EaXJJYlkwRnZWeHFYMy8wYWtYRkVY
b2FMZEpJaVhDTjV4SGdYd0gxWlA2K3pRaCtrVnA1Cnd3cHExa3hmSW9zQlVoNVVXd0FSQVFBQi9n
a0RDRjVkZHFUR1greGNZSlcrSDM2M0hzZ0N2VW9rZkFTWExyV1YKU01uaFJpK3Z0KzUxVUcrRUNC
ZktNNmVhdHh0V2drd1VDbUliTWRIRkVLdHY3TC94VGxobDJDL051WGFKc25IZQpSQU1XZjJFaC9p
d09yWVlYMGlPV1hnQU9ud0Eya2Q2NC81Q24zTXk1SG9QbGR1UkkzZGllZlR4c29Jc1lraU9LClVI
c2Nia3lhTGVuN3Y4Q3ZVMkhxYTFVdUlIa2RlZytzd0VsUXZ4YUFLZncwNjZrTzdraGZBSlZHQVYy
Z09YUWoKSzZUQllvZjlpaFE3cmFnVHB2NWJ1L3N5VXZ5NkNwUEdKTHdBc0NrOW1leS9KTHdzbTJM
TFV4WmczcHIyNDg4dgo5T1RIbGxNUjZOaHZLSFhTRC96U1pURzdSR3JvTDMwZ1NuZjg4QzhMRWYr
Um4zMFhtNnJaSnp6aHpvbWU2YnBMCm9HZnRmcEQzUE1iUGNjWDJWS0JMRTF5cWZUaFk0MVk0SVE3
bkN0V2hQSVRzc0NHZXExZDIvaVRPVlhXaERrRFoKSUhFSlZ1VVNlNEtVZDg4MmtTSkdNRG05c2Zl
WFVWbTU4NGRWQ3Roamh2bTRwUXRlV3lwenlaNi83Wi83UTNpRgp4ZnZsVEwvdThNQmV0dFVSMmR0
ZDloK2hOL0JhTjlBdEFhOTZvRnBWNVdPcThJbjdTMjRuSnpHdzFJK3BaSSt1ClpNUDM5R1Fnak1Z
SUpxQk1jeXhMMzdJb0E0ZU9PMWJtRzNmb3FZcnh2NW9waVhBaHBjQzJmTk9aQ29aK1pCNDkKVlIx
dFVWSk5DajQ2M1dRcWdRQ0t2RzU5SWZRWTJZWDhYcmJMbVJNSkRqdUFBazJBVlVVS29BRlFOVEtL
SnVCbwpmcGJqbU1pakhCVTVkY0hYd2xvVDlpSHVYL1Zvd2NlWEp3TVhzNFlvS0VpLzd1bkZady9m
aXFrMlBKRW0vUldtClhKelJxZExkSGlRZUlVdlBmOEhYclZCcm1WaWhFWXRFRlZnbFRuUStvTXFt
L1JBOXdIZndJSHlub2VEOXpEcWUKNk9rSnJ2NFgxOTFzTnFJQjZIcFBib2lWQW5XSUZsclF3bkJH
OWoybHFWL2VBTjhocmFtL3VjYmtuUkV5TTJxRgpwSE8rK2lkd0pCQ242NHdKQStrMGVYdWRCdFVB
ZGN5ZE9FNnFKY1BON0hyVXVVdXErQklOblFhVFM4TENoQVFZCkFRb0FEd1VDVzZRSE5BVUpEd21j
QUFJYkxnRXBDUkR5RGYzanFWekxYOEJkSUFRWkFRb0FCZ1VDVzZRSE5BQUsKQ1JEdlE2Z1pyTWQ5
Z3JydUIvMFIyNmU5SDJSZm9ZYmluQ3hUaGp4dkVkZ0wwMmQ5ZjdaeUVWRTc1ZTZIaDRCTQpNNjhX
WnZhamhYT0Nkd01ZK21RMTROU09QZDNvc3FaRVRNZm94K0Nzd0lRektRRW9UbDFTR3FpM1M3Z0t5
NERmCnFrMVlVQlQxUzQ4VitEMW1KdGc5aGJvOXlpVkZTMmRoZ1Vhekx3elhQZW1FUzBXYkw1WHYx
RTM5cXB3ODludXMKcUszbEpUMW5DS0RRRTJzVVUvdS8rK3pJUkxYSDRrbjVGUks2SHlrSkRmS1o3
dVZGMU9DV1BiQ2xBTTNFWXlDdAptUmlBOTkxaW5GRG5IS0FSdi9WU0gyRG5kQlFFdkc0MmUvTmIr
M2lxOHA4L01FSXA0VHJDMWhsVVVEeWV0bnN1Cis4U1p3SHVYKzdYSkVjWnRFOHhacDZiVE9IKzlq
Z1BuZTBrdFNqUnZMOU1QLzFUMDdsRTF5cHY1d0oxMFN5d2gKQVh4Qnlqcm5SRktLWEVONjB0Q3ky
MGp2TEhlNzByRytnT0dWZU5Ld0JxekZtUkJQTVRzSmxMS3RqWEdGWnFndgpkR3Y3RzluMDRQOHdk
TVlYTlVLOUoyL1RRYjQ0UFhCRUM3eFRBY0tiUzZEY0V0LzZNb1RRankzZlp1SUNwQ3JlCmVweEZK
TUV5RU1OdGNQd3NUdEY2T3BHRjdRa0psdVBzTUVkR24wd3ZxY05uZ2Y3cmp6ZXVRaVNzN3ZJOGs3
RkcKcG1TWHRrYW1PRnVJQWJEdEJrb3IvVitaTktFNEdZVEJpU0VMR2xzMThBK1N2b0VKRGVuSVBE
M1prZjZhZDNMRwpLbUxMWXFQZXZLNlFLOTVxa0MvYldFcExPRFVOaGVBM0hTRit3dE1OOGpEYVZG
eTJ3aGZUaHVIZlVsZU9KZVlKCnFiK1hJWnp5UWZEQS9ET2Z6cW9pQzIyNVRtY3hES0g1SmtFUFo1
ZldPcDM2ZXAxSnIyRzBxb0FSZUFvMjE5a00KVkRLazNRZW05dldPbU1lcWJMSnBZZXA3VEIvWndK
OEU5Q1FNNmhKdU5oSWRzOFlvQ3lSVWFTajFJbEFuaW1zZApPUlNlNER2TXZVdkFFekR3NWVFVHZo
UDF5RERTY0hRWUQrSVFTQm5HSDRwK2lydVhJczNlZVM5dEtDK2JTSHJjClJzcVFlMGI0aGVHTlZJ
S2UyaDFUSE9vOUdrdXV2OFhONTBqZnFCK0NKRnVhSTRnRS9yaWFFNnlYTUxOcE1WclQKMVU5SS9V
bmt5bnRYaVh3Sk5kMnFBVElKRjZTdmltR2w2MFp5V3FHM0ZmRXM4Ryt0ME9OQy9rcjMyd2crSjFY
bwpnb1JQMG40bC9UY0dQL0NCTitxdkczUTF4OE1HQkZ1a0J6UUJDQURXWlBMeGdGY3lkSkh5d0V4
Z2NSdzNpSVpCCnVrMTZiZmdOQWdPUVRqL1dHUVRUYWRKZG4zZkE5eFAwd2t3UEI5TEFtMXozalFt
aGZuV3k0aHNwdi9QN0J4YlQKMlFER3U3TzJvN0FFbzVPU2RVemx6RVlkQjFDYTYxRmxZaVdVbU95
OGx3NnkweXVQRUtndEJ0elN5WVBUYjdHSQptYWtPRjhEQnVVdzIxMGJyVWVYdUhlRVdMWWVGb2tL
WGh6aTFSeW5PTHQzdnJiVUF5UHJmenRneGo0N052UzluCmFVYm9CSE11NWNKa3RhL1dycG1NcDNk
ZE5Fa2E4OFZDWXA4REtvUkhjM01MbWNyRHBOcE4vV0NZcUxFaXlGMzQKTTYrNUJIcG13cXMvSGxu
c29VSFJQbmdnR2Z0ZlNacWwzV0I4VmsyUEwydWxXci93Vmt2anEweC9Ra2lyQUJFQgpBQUgrQ1FN
SVVJeHIxemxMQUk1Z3FQc3NlS0Y1Mk9iOFFaY2puVUZKZkVJZy8yZkRXWG9MVUJmOTdOSnpMVVRY
ClVYRUtWUTh0TURRTmdPKzRWU3YyTXplQUQxaFlSQyt1ek1tbU9SaFMweUF4VXZ5dGpMalNKWW4z
V2VjOVlMWS8KSURVbEU1dDRkYlBFRWtndFBJUmJlbXJEanduNFVISVFtOUwxdy84V0JBUnlXVDRv
WW9MeThlUWQyWVY3c3NtbgptR2FPbnNvckZSREkrNm9JajByWktod3hOK3JYTVZpSzFNSElteDgr
Q0xlK25ydDRDY29VSHE4V1JjSytIcE5SCld5YUZacmVzNWZwNGNKbElhQ0lBc1ppZGNwa240L0pK
cnFtZVdyYWZER1g5UnUrUTQ0c3h2bjF6NEJQV3JHUTkKcXFMYStpTUlac3N3d3RueHFQNjRMK3Mz
SnVpcFNVQlFBNlB4cnh4ajlpNXBBUjJXRnR6L0NsbnZyTGxnNGwrUAovM0lkbUpzS1VsSE84YVZD
YWNzb2VJMWhxUFMvYXk4d1NoZmtYaFJ5b3pYK3JSTEF3Yk05NjZJV0x4eUtiMUxqCm9BNEpQSS9p
WlZpT0d1ejh0bThoZnNDVVk5YVZKSmk1Q2JEWE1YMVA1K3lEL3FiUEZucUdXU0hnYkprTXlodmkK
b1ZBeHMwVmNMYzVHVytCTTllSCt3OXNaWTJjZlpMTk91Wkl1bDVmbU9GR2RlVGNVRU0wUStUQlZU
RGE3cmZXRgpidHovNTBRQlYwOWQwWTZkNHQvZ1QrWCtHM3k0YmV4T0tDa1RnczIyZnhmUXlWSTN5
dDI4ZmlqYnlRUlhDOWN3CmMyeENmaGpXK2dpNHlrVlV1dFdwZHdlWTlOdnRtS2JjSEE5ZVNIRXdT
VWZLbjlVUTkrdHU1aC9SRUc3VkpwYUUKSzlrZWlCb3AyQ1RIbkdnMFBUNGxlS3BjWUFGT3Z5Q3ly
MUpnRmNJeXRSWDdvMlVBZHZ0TnprLzdTVjhhamJMMQpEaE1mS2dCcnFZNUVnVTJFMERpbW41bUlH
ZzRpeXlnNjNXYTAveDQ0VEFRN21jeHNhNEs4UGhrbzBWTnFZbGFMCkliaVRRNThoVjdLcnVBc0Q3
Z0pPSTQ5MG1saTZiVHd6WGtwRlBidDVlNEdSNmpGTkg4NUVtckFua2JWUzlCZXgKbmtLUlo3MWRs
QjdvbCt5Z0NrQlhEbDhIT08wbXV6SlVLb3Vjd3NLRUJCZ0JDZ0FQQlFKYnBBYzBCUWtQQ1p3QQpB
aHN1QVNrSkVQSU4vZU9wWE10ZndGMGdCQmtCQ2dBR0JRSmJwQWMwQUFvSkVPZHBhWXhzQ2FkakF4
b0gvUnM3Clc2QVhmWGRtUkZlczZsa1dIUUpKTkd1V1p6S21GUlRDbzhSeFdwUnNWaFhpL0lsQlRt
MVp5cE5uYWZlUXlqYlQKWmRWbHErVFBVblFJazN5RnNsbjV1UytMVTBGVVJOT0FVb2ZWWGgvbThW
Wk1uNXpnbmE3dGY3Y003WnpKUlNvaQp2c2FhV0NGanZudTVGZWozaW1OWlNzZWtUalZ4YkJjV1JX
NkgvNXNnT2w5WGZuN0dIOVFwcmNYL0JWMzJkSURRCnZOaS9kR1VIMXJwWFdyNlVFWWViL1l0NDg2
WlRzMEd2UXlCQy9KVndKQjIvZm5OVW1veXRyQjZWOGFDaEtzS0oKUFpSd0ZaUzhmQTg2eTRreG1U
ZWtpTlgrUnQxdWIzTTNmMjJGcVlIOVRSY25LQWFNVnNPR21pTzNjdXVlZzVicQpuNTlZUzJ1NDZx
UlMvYWZmWDkyYUNBLy9jQ2FRaHlrbnpOVDRJUVBoby9reTJPMlZUNHhlL0ZTK1NiUi96MWZsCnpx
M1lzMDFJYmhyREQwbTF6a3dMZHc0V0o5R0t6UHJIaVBFRmRXTFA4aDluWlUvbXhpdVUwWFlDZ0lW
c05mVEcKSGlIb2FSd1ZFMlRxTFltODd5RVY5WWFFV3hXNWluMmdsdksyUU9IU21xc2ViWlgyQzkr
VHBXTi9hd0JqNENZMgptK1dCc0Nqbm5tWU0yb2NlajBZaUpjMzFUSGFTZUhIUVVINXhhWkk2QTl5
cVp6ak9XTW1SWVhTWEJCTU4vMzYxCjNIMG0vdmNjSFhkZHF6V1ZiOTBuaWFONElIMCtSRjNhTXU2
Z3A3eUJCN2Vnek9MVzdvYXZnQnlnLysvdWNHR0YKY3pDeUo4WnMwc2hoSW5rTnZ4ZkhkYVhTVE04
QVVkSHF4eE5Wb09VYmlLbis2YmRRdGhMM2Y2QXhSc292VnUySwpCd1hxK21MMENsTGNyVWhVVnh4
YVA5SC9OVXRJOUFydUF3TTlqcXB6UlZIRXgrZXpleWEyUnpnSXV4Qm16SDhWCmlGeG9TTWRxMURW
ejVxaitEZGJSRzFXZ1k5UWE2dzl4ZkdKN29xYnFmTXk2RDZPeUJBZC9JKy9KVUo3eVRrckIKampP
eFZ0RGhtZ0JFN25vZHB6cUpPWEdYcm9kRitjVnR3RUN0ZDdDSlFFbzEyQU1OQ016dmJ0Z094QmZW
cy9DQwp6YTBGVDdKQ1hKc0ljcTJocEUyY0E4TG1UbzlLdTcxcXBidC9oMHh3emU0RHF4Q3BFOURk
ZHBLTWNkWkxoSnRUCmlldjdkQ00xOW51YURnL0ZUM2hLOEZaNFVyWGxMWmg3L1BSVHVLb0hXUkFY
NkdwOHZadi9jVUlZN0VNYkhKUnkKWjZZPQo9ZW9TWgotLS0tLUVORCBQR1AgUFJJVkFURSBLRVkg
QkxPQ0stLS0tLQo="""
    )

#SyBpaHAgaCBwZm1oeS4gCktjIGdpa3YgcGZtaHksIHlzIG9tbWJrY252IGlocCBlbWx4eW0gYmtnZ2JtIHBteXhjdi4gCkdpbXMgaXhkZG1wIGhmeHFjcCB5bSBrYyBoIGxrZmxibSwgYmhxbmlrY24sIGhjcCBscWdna2NuIHltIHVrZ2kgZ2tjcyB1aWtkdi4gSGNqa21ncy4gCkloZGRrY212di4gSGNubWYuIEJ4Y25rY24uIApHaW1zIGhiYiBpaGdtcCB5bS4gClVpbWZtdG1mIEsgdW1jZyBnaW1zIG94YmJ4dW1wLiAKSyBseHFicCBjeGcgbXZsaGRtLiAKWGNtIHhvIHlzIHBteXhjdiBsaHltIHFkIGd4IHltLiAKR2ltIHBteXhjIHhvIHZocGNtdnYuIApLZyB4b29tZm1wIHltIGggb2J4dW1mLiAKSyB6a2x6bXAga2cgaHVocywgaGNwIGdpbSB1aWtkdiBsZmhsem1wIGloZnBtZiBnaWhjIG10bWYuIApLZyBsaHltIHFkIGd4IHltIGhuaGtjIGhjcCB4b29tZm1wIHltIGd1eCBvYnh1bWZ2LiAKSyB2bGZtaHltcCwgZHFjbGlrY24gaGNwIHZsZmhnbGlrY24gaGcgZ2ltIHBteXhjLCBoY3AgeXMgdnprYyBlbWxoeW0gcGZtY2xpbXAgdWtnaSB5cyBlYnh4cC4gCktnIHhvb21mbXAgeW0gZ2lmbW0gb2J4dW1mdi4gCkhjcCBLIHVtZGcgYmt6bSBjbXRtZiBlbW94Zm0sIGdoemtjbiBoYmIgeG8geXMgZW1ocWdrb3FiIHBteXhjdiBrY2d4IHlzIGhmeXYuCg==

    poem_s1 = Poem(
    author = "sayori",
    title = "Dear Sunshine",
    text = """\
The way you glow through my blinds in the morning
It makes me feel like you missed me.
Kissing my forehead to help me out of bed.
Making me rub the sleepy from my eyes.

Are you asking me to come out and play?
Are you trusting me to wish away a rainy day?
I look above. The sky is blue.
It's a secret, but I trust you too.

If it wasn't for you, I could sleep forever.
But I'm not mad.

I want breakfast."""
    )

    poem_s2 = Poem(
    author = "sayori",
    title = "Bottles",
    text = """\
I pop off my scalp like the lid of a cookie jar.
It's the secret place where I keep all my dreams.
Little balls of sunshine, all rubbing together like a bundle of kittens.
I reach inside with my thumb and forefinger and pluck one out.
It's warm and tingly.
But there's no time to waste! I put it in a bottle to keep it safe.
And I put the bottle on the shelf with all of the other bottles.
Happy thoughts, happy thoughts, happy thoughts in bottles, all in a row.

My collection makes me lots of friends.
Each bottle a starlight to make amends.
Sometimes my friend feels a certain way.
Down comes a bottle to save the day.

Night after night, more dreams.
Friend after friend, more bottles.
Deeper and deeper my fingers go.
Like exploring a dark cave, discovering the secrets hiding in the nooks and crannies.
Digging and digging.
Scraping and scraping.

I blow dust off my bottle caps.
It doesn't feel like time elapsed.
My empty shelf could use some more.
My friends look through my locked front door.

Finally, all done. I open up, and in come my friends.
In they come, in such a hurry. Do they want my bottles that much?
I frantically pull them from the shelf, one after the other.
Holding them out to each and every friend.
Each and every bottle.
But every time I let one go, it shatters against the tile between my feet.
Happy thoughts, happy thoughts, happy thoughts in shards, all over the floor.

They were supposed to be for my friends, my friends who aren't smiling.
They're all shouting, pleading. Something.
But all I hear is echo, echo, echo, echo, echo
Inside my head."""
    )

    poem_s3 = Poem(
    author = "sayori2",
    title = "Blue",
    text = """\
I stubbed my toe this morning
The bus made me late to school
Every teacher so far today
Treats me like a fool

Lunch was cold potatoes
I missed the catch at gym
The stack of homework for tonight
Is looking pretty grim

Days like this I should be
Feeling awfully blue
I'm not sad; how could I be?
I'm sitting next to you"""
    )

    poem_m1 = Poem(
    author = "monika",
    title = "Hole in Wall",
    text = """\
It couldn't have been me.
See, the direction the spackle protrudes.
A noisy neighbor? An angry boyfriend? I'll never know. I wasn't home.
I peer inside for a clue.
No! I can't see. I reel, blind, like a film left out in the sun.
But it's too late. My retinas.
Already scorched with a permanent copy of the meaningless image.
It's just a little hole. It wasn't too bright.
It was too deep.
Stretching forever into everything.
A hole of infinite choices.
I realize now, that I wasn't looking in.
I was looking out.
And he, on the other side, was looking in."""
    )

    poem_m3 = Poem(
    author = "monika",
    title = "Peace in the Sun",
    text = """\
In the endless span of our worlds reborn
When this life is but thorns and cold pain
Have I a home amongst empty Earths?
Is there a place where it rains?
Our sun pretends to reach us in here
It's rays of fake warmth never cease
I look up and wonder, in this prison of time
If there's a place\n\n
            where I\n\n\n
                        may find peace\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n
please"""
    )

    poem_mcs1 = Poem(
    author = "mainc",
    title = "Red Balloon",
    text = """\
The string flicks at my fingers as it slips away
A careless moment
Perhaps a lapse in attention
My solitary red balloon makes an escape

My heart skips a beat
Words of frustration bubble to my throat
But there's no use dwelling in the past

Why does it run away?
It bobs and weaves
Will I reach it with a jump?

I give chase
After my red balloon
But it is far too late

My balloon is of the heavens now

And I,

        Anchored

                    To the Earth"""
    )

    poem_mcs2v1 = Poem(
    author = "mainc",
    title = "My Garden",
    text = """\
Every day I tend my garden
Rows and rows of delightful crop
I walk up and down with my pail of water

        A sprinkle here...
                A dash there...

Water for every one of my thirsty friends!
Until I reach a clump of weeds...
Those dirty, nasty weeds!
I refuse to water icky weeds

But a funny thing keeps happening
The less water they get
The more my weeds grow!

And soon...

I'll have no garden at all"""
    )

    poem_mcs2 = Poem(
    author = "mainc",
    title = "My Garden",
    text = """\
Every day I tend my garden...
I walk with my pail of water
Along the rows of delightful crop

        A sprinkle here...

                A dash there...

Water for every one of my thirsty friends!
Until I reach a clump of weeds...

I refuse to water dirty and icky weeds...

But a funny thing keeps happening
The less water they get
The more my weeds grow!

And soon...

I'll have no garden at all"""
    )

    poem_mcs3 = Poem(
    author = "mainc",
    title = "The Shore Empyrean",
    text = """\
On a beach grim and coarse
I stand by a churning sea
Whispers move across the water
Speaking through the icy breeze

Rooted to the ground
My bare feet begin to bleed
I’ve come but on a whim
My dark desires here to feed

By freshly wretched terror
Fingers breach the roiling waves
Shadows in the foggy night
Abandon watery graves

As death approaches my lonely shore
My heart fills with joy and dread
I steel my nerves against the cold
And meet the living dead
"""
    )

    poem_mcn1 = Poem(
    author = "mainc",
    title = "Closed Door",
    text = """\
Does this door open for anyone?
My shackled feet
Beg me to run
Will I burst outside
And feel the sun

Does this door open for you?
If I take your hand
And walk you through
My aching heart
Has never felt so true

Does this door open for me?
If I beg and plead
Will I soon see
A day where we
Can be set free"""
    )

    poem_mcn2 = Poem(
    author = "mainc",
    title = "Light in my Window",
    text = """\
Light has not shown through this window
In a very very long time
Why has it forsaken me?
I've committed no crime

Part of myself has given in
A long long time ago
The rest of me still wonders
If the others truly know

        When I die
        Will I leave

                A grave
                Of skull and bone

Or the knowledge
That I really am
Truly
         just
                alone
"""
    )

    poem_mcm1 = Poem(
    author = "mainc",
    title = "The Ashes Rebuilt",
    text = """\
In the blink of an eye
My world has fallen apart

The sky ruptures
       Birthing great darkness

Splinters dance across the heavenly ceiling

In an agonizing instant

           I am swept
           Into a stream of nothingness

Followed by silence
\n
            An explosion
\n\n\n
                        And a horrifying light
\n\n\n\n\n\n
                                   Bringing my body
\n\n\n\n\n\n
                                       t    o         a
\n\n
                                w      o      r      l      d
\n\n\n
                        r        e        b        o        r        n
\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n158"""
    )

    poem_mcy1 = Poem(
    author = "mainc",
    title = "Candle",
    text = """\
I wake to a world of darkness
Alone-
        in the swirling mists

No light to help me find my way
No place to call a home

Stumbling-
        bumbling-
    -through the uncertain...

My feet slip and lose their grounding
Slick rock
    and
        bumpy path
Are not friends to the cold and lost

I find with searching toe
After hours of desperate wander
A candle of wax and wick to burn
And dry flint with which to light it

My hand shakes and slips
As I bring life to my new friend

I tend to this small candle...
The shroud surrounds me all the same

--

I wander still through a world of darkness
My lonely flame and I

Together, though the path is hidden,
We will find a better way"""
    )

    poem_mcy3 = Poem(
    author = "mainc",
    title = "",
    text = """\
I want to run
But it's too late for that now

I want to scream
But my tongue is frozen in fear

I want to stand
But life is lived on my knees

I want to warn them
But who will believe me?

I want to save her
But I made my choice long ago\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n
158--158--

I AM LOST TO D-7#t0x@
HER THIRD EYE DRAWS ME IN"""
    )

    poem_mcy2 = Poem(
    author = "mainc",
    title = "It Feeds",
    text = """\

I see a tree
When I close my eyes

That dresses itself in light


Shimmering leaves
Of amber hue

Push back the prowling night


By its thick base
I may sit

And keep away the storm


Heaven knows
That hard cold bark

Will never keep me warm


With my toe
I dig and scrape

At the unforgiving mud





Find
       the
             tree's






                           Hidden      roots







            And       feed        it        my        own         blood"""
    )

    poem_mcy2ori = Poem(
    author = "mainc",
    title = "It Feeds",
    text = """\
I see a tree
When I close my eyes
That dresses itself in light

Shimmering leaves
Of amber hue
Push back the prowling night

By its thick base
I may sit
And keep away the storm

Try as I might
Hard cold bark
Will never keep me warm

With my toe
I dig and scrape
At the unforgiving mud

Find the tree's
Hidden roots
And feed it my own blood"""
    )

    poem_goodbye = Poem(
    author = "mcgb",
    title = "",
    text = """\
To my dear companion:

As I’m sure you have already guessed, this is no ordinary game. Locked within are horrific secrets with unimaginable power. Power to change the very fabric of reality.

This power has the potential for great good, but also for great evil. I failed to realize the gravity of this phenomenon until it was too late. For that, I am sorry.

Do not despair. This is not the end. The Literature Club will indeed meet again.

We won’t remember what happened here, but…

If you can, when that time comes, please tell Monika that I am so, so sorry.
\n\n\n
...
\n\n\n
I have one last favor to ask of you.

Please....Live your life. Be free in the wonderful world outside the bars of my cage.

Savor every breath and heartbeat. Feel the wind brush your face. Stand beneath the sky and bathe in the glory that is your one and only life. It is more sacred and beautiful than you can possibly imagine.

Live, because my friends and I would give anything to be in your place.

Live.

For us.

Goodbye my friend. Thank you for everything. I’m grateful that in my short, tortured existence, I did not have to be alone.

                                    Signed,
                                        The one with no name
           """
    )




#These are the images used to show a poem
image paper =  "images/bg/poem.jpg"

#This is the glitchy paper
image paper_glitch = LiveComposite((1280, 720), (0, 0), "paper_glitch1", (0, 0), "paper_glitch2")
image paper_glitch1 = "images/bg/poem-glitch1.png"
image paper_glitch2: #The animated part of the paper
    "images/bg/poem-glitch2.png"
    block:
        yoffset 0
        0.05
        yoffset 20
        0.05
        repeat

#Animations for the poem
transform paper_in:
    truecenter
    alpha 0
    linear 1.0 alpha 1

transform paper_out:
    alpha 1
    linear 1.0 alpha 0

#Defines the screen for the poem
screen poem(currentpoem, paper="paper"):
    style_prefix "poem"
    vbox:
        add paper
    viewport id "vp":
        child_size (710, None) #Subwindow size for showing text
        mousewheel True #make scrollable
        draggable True
        vbox:
            null height 40
            #Text style is determine by the author
            if currentpoem.author == "yuri":
                if currentpoem.yuri_2:
                    text "[currentpoem.title]\n\n[currentpoem.text]" style "yuri_text"
                elif currentpoem.yuri_3:
                    text "[currentpoem.title]\n\n[currentpoem.text]" style "yuri_text_3"
                else:
                    text "[currentpoem.title]\n\n[currentpoem.text]" style "yuri_text"
            elif currentpoem.author == "sayori":
                text "[currentpoem.title]\n\n[currentpoem.text]" style "sayori_text"
            elif currentpoem.author == "sayori2":
                text "[currentpoem.title]\n\n[currentpoem.text]" style "sayori_text_2"
            elif currentpoem.author == "yurif2":
                text "[currentpoem.title]\n\n[currentpoem.text]" style "yuri_font_2"
            elif currentpoem.author == "natsuki":
                text "[currentpoem.title]\n\n[currentpoem.text]" style "natsuki_text"
            elif currentpoem.author == "monika":
                text "[currentpoem.title]\n\n[currentpoem.text]" style "monika_text"
            elif currentpoem.author == "mainc":
                text "[currentpoem.title]\n\n[currentpoem.text]" style "mainc_text"
            elif currentpoem.author == "mcgb":
                text "\n\n[currentpoem.text]" style "mainc_gb"
            null height 100
    vbar value YScrollValue(viewport="vp") style "poem_vbar"

    #use quick_menu

#Basic styling for all poems
style poem_vbox:
    xalign 0.5
style poem_viewport:
    xanchor 0
    xsize 720
    xpos 280
style poem_vbar is vscrollbar:
    xpos 1000
    yalign 0.5
    #xsize 18
    ysize 700
    #base_bar Frame("gui/scrollbar/vertical_poem_bar.png", tile=False)
    #thumb Frame("gui/scrollbar/vertical_poem_thumb.png", left=6, top=6, tile=True)
    #unscrollable "hide"
    #bar_invert True

#Styling for each of the authors
style yuri_text:
    font "gui/font/y1.ttf" #font used packaged with the game
    size 32
    color "#000"
    outlines []

style yuri_font_2:
    font "gui/font/y1.ttf" #font used packaged with the game
    size 36
    color "#000"
    outlines []

style yuri_text_2:
    font "gui/font/y2.ttf"
    size 40
    color "#000"
    outlines []

style yuri_text_3:
    font "gui/font/y3.ttf"
    size 18
    color "#000"
    outlines []
    kerning -8
    justify True

style natsuki_text:
    font "gui/font/n1.ttf"
    size 28
    color "#000"
    outlines []
    line_leading 1

style sayori_text:
    font "gui/font/s1.ttf"
    size 34
    color "#000"
    outlines []

style sayori_text_2:
    font "mod_assets/Grundschrift-Light.otf"
    size 28
    color "#000"
    outlines []

style monika_text:
    font "gui/font/m1.ttf"
    size 34
    color "#000"
    outlines []

style mainc_text:
    font "mod_assets/Inkfree.ttf"
    size 26
    color "#000"
    outlines []

style mainc_gb:
    font "mod_assets/Inkfree.ttf"
    size 24
    color "#000"
    outlines []


#This defines the function that shows the poem with the following variables
#    poem - String as the key key for the poem being shown
#    music - Boolean to play music
#    track - What music to play, default to bgm_5 for the author
#    revert_music - Should the music go back to normal after the poem?
#    img - the image to show in the background, used for if a character can be seen behind the paper
#    where - The location of the image showm
#    paper - Use a special paper, like for Yuri's madness poem
label showpoem(poem=None, music=True, track=None, revert_music=True, img=None, where=i11, paper=None):
    #If no poem key is given, just go back
    if poem == None:
        return

    play sound page_turn
    #If a special track is chosen, play it, otherwise swap over to the character's
    #special version of "Okay, Everyone!"
    if music:
        $ currentpos = get_pos() #The current point in the song
        if track:
            $ audio.t5b = "<from " + str(currentpos) + " loop 4.444>" + track #change music
        else:
            if todayspoem == "monika":
                $ audio.t5b = "<from " + str(currentpos) + " loop 4.444>bgm/5_monika.ogg"
            elif todayspoem == "yuri":
                $ audio.t5b = "<from " + str(currentpos) + " loop 4.444>bgm/5_yuri.ogg"
            elif todayspoem == "sayori":
                $ audio.t5b = "<from " + str(currentpos) + " loop 4.444>bgm/5_sayori.ogg"
            elif todayspoem == "natsuki":
                $ audio.t5b = "<from " + str(currentpos) + " loop 4.444>bgm/5_natsuki.ogg"
            else:
                $ audio.t5b = "<from " + str(currentpos) + " loop 4.444>bgm/5_" + poem.author + ".ogg" #Play the special character Okay, Everyone! for the character
        stop music fadeout 2.0
        $ renpy.music.play(audio.t5b, channel="music_poem", fadein=2.0, tight=True)
    window hide

    #Show the background paper
    if paper:
        show screen poem(poem, paper=paper)
        with Dissolve(1)
    else:
        show screen poem(poem)
        with Dissolve(1)
    $ pause()

    #Show an optional character in the background
    if img:
        $ renpy.hide(poem.author)
        $ renpy.show(img, at_list=[where])
    hide screen poem
    with Dissolve(.5)
    window auto
    #After the poem is done, switch back to regular version of Okay, Everyone!
    if music and revert_music:
        $ currentpos = get_pos(channel="music_poem")
        $ audio.t5c = "<from " + str(currentpos) + " loop 4.444>bgm/5.ogg"
        stop music_poem fadeout 2.0
        $ renpy.music.play(audio.t5c, fadein=2.0)
    return
